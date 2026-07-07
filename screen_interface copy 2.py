#!/usr/bin/env python3
"""Marlin 3D printer HTTP interface with local screen sync."""

from __future__ import annotations

import logging
import os
import tempfile
import threading
import time
from pathlib import Path
from typing import Optional
from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from printer_comm import (
    PrinterSerial,
    MATERIAL_PRESETS,
    detect_serial_port,
    get_default_baudrate,
    iter_gcode_commands,
)
from screen_interface import PrinterScreenController, PrinterState
from stl_to_gcode import convert_stl_to_gcode

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
printer = PrinterSerial(detect_serial_port() or "/dev/tty.usbserial-A9ALT7RR", baudrate=get_default_baudrate())
screen_controller: Optional[PrinterScreenController] = None
_print_material = {"material": "PLA", "nozzle_temp": 200, "bed_temp": 60}
_last_gcode_path: Optional[Path] = None


def build_status_payload() -> dict:
    payload = {
        "connected": printer.connected,
        "state": printer.state,
        "print_progress": printer.print_progress,
        "print_file": printer.print_file,
        "is_printing": printer.is_printing,
        "temperature": printer.current_temp,
        "endstops": printer.endstops,
    }
    if printer.connected:
        payload["temperature"] = printer.get_temperature()
        payload["endstops"] = printer.get_endstops()
    return payload


def _sync_screen_status() -> None:
    if screen_controller and printer.connected:
        screen_controller.update_status({
            "extruder_temp": printer.current_temp.get("extruder", 0),
            "extruder_target": printer.current_temp.get("extruder_target", 0),
            "bed_temp": printer.current_temp.get("bed", 0),
            "bed_target": printer.current_temp.get("bed_target", 0),
            "is_printing": printer.is_printing,
            "print_progress": printer.print_progress,
            "print_file": printer.print_file,
            "state": printer.state,
        })


def _background_screen_sync() -> None:
    while True:
        try:
            _sync_screen_status()
        except Exception:
            pass
        time.sleep(1.0)


def _command_timeout(cmd: str) -> float:
    if cmd.startswith("G28"):
        return 120.0
    if cmd.startswith(("M109", "M190")):
        return 600.0
    if cmd.startswith(("G0", "G1", "G2", "G3")):
        return 60.0
    if cmd.startswith(("M104", "M140")):
        return 120.0
    return 20.0


def _initialize_printer() -> bool:
    if not printer.connected:
        return False
    for cmd in ["M110 N0", "M82", "G21", "G90"]:
        if not printer.send_and_wait(cmd, timeout=10):
            logger.error(f"Initialization failed: {cmd}")
            return False
    return True


def stream_gcode_to_printer(gcode_path: Path, nozzle_temp: int = 200, bed_temp: int = 60) -> tuple[bool, int]:
    if not printer.connected:
        return False, 0
    commands = iter_gcode_commands(gcode_path)
    if not commands:
        return False, 0
    printer.state = "preparing"
    printer.print_progress = 0
    printer.print_file = str(gcode_path.name)
    printer.is_printing = True

    def _send() -> None:
        try:
            if not _initialize_printer():
                raise RuntimeError("Printer initialization failed")
            if not any(c.startswith(("M109", "M190")) for c in commands):
                if bed_temp > 0:
                    printer.send_and_wait(f"M190 S{bed_temp}", timeout=600)
                printer.send_and_wait(f"M109 S{nozzle_temp}", timeout=600)
            if not any(c.startswith("G28") for c in commands):
                printer.send_and_wait("G28", timeout=120)
            printer.state = "printing"
            total = len(commands)
            logger.info(f"Start print: {total} commands")
            for index, line in enumerate(commands, start=1):
                timeout = _command_timeout(line)
                if line.startswith(("G0", "G1", "G2", "G3", "G28", "G90", "G91", "G92", "M104", "M105", "M109", "M140", "M190", "M106", "M107")):
                    ok = printer.send_and_wait(line, timeout=timeout)
                else:
                    ok = printer.send_command(line)
                if not ok:
                    logger.error(f"Command failed: {line}")
                    break
                printer.print_progress = int((index * 100) / max(total, 1))
            logger.info("Print stream finished")
        except Exception as exc:
            logger.error(f"Print job failed: {exc}")
        finally:
            for cleanup in ["M104 S0", "M140 S0", "M84"]:
                printer.send_command(cleanup)
            printer.print_progress = 100
            printer.is_printing = False
            printer.state = "ready"

    threading.Thread(target=_send, daemon=True).start()
    return True, len(commands)


@app.route("/")
def index() -> str:
    return render_template("index.html")


@app.route("/api/status")
def status() -> dict:
    return jsonify(build_status_payload())


@app.route("/api/connect", methods=["POST"])
def connect() -> tuple[dict, int]:
    if printer.connect():
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Connection failed"}), 500


@app.route("/api/disconnect", methods=["POST"])
def disconnect() -> dict:
    printer.disconnect()
    return jsonify({"success": True})


@app.route("/api/gcode", methods=["POST"])
def send_gcode() -> tuple[dict, int]:
    data = request.json or {}
    cmd = str(data.get("command", "")).strip()
    if not cmd:
        return jsonify({"error": "command is required"}), 400
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500
    ok = printer.send_command(cmd)
    return jsonify({"success": ok, "command": cmd})


@app.route("/api/move", methods=["POST"])
def move() -> tuple[dict, int]:
    data = request.json or {}
    axis = str(data.get("axis", "")).upper()
    distance = float(data.get("distance", 10))
    speed = int(data.get("speed", 1200))
    if axis not in ["X", "Y", "Z"]:
        return jsonify({"error": "Invalid axis"}), 400
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500
    printer.send_and_wait("G91", timeout=10)
    printer.send_and_wait(f"G1 {axis}{distance} F{speed}", timeout=60)
    printer.send_and_wait("G90", timeout=10)
    return jsonify({"success": True, "axis": axis, "distance": distance})


@app.route("/api/zero", methods=["POST"])
def zero_axis() -> tuple[dict, int]:
    data = request.json or {}
    axis = str(data.get("axis", "Z")).upper()
    if axis not in ["X", "Y", "Z"]:
        return jsonify({"error": "Invalid axis"}), 400
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500
    printer.send_and_wait(f"G92 {axis}0", timeout=10)
    return jsonify({"success": True, "axis": axis})


@app.route("/api/heat", methods=["POST"])
def heat() -> tuple[dict, int]:
    data = request.json or {}
    temp = int(data.get("temperature", 200))
    target = str(data.get("target", "extruder")).lower()
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500
    cmd = f"M140 S{temp}" if target == "bed" else f"M104 S{temp}"
    ok = printer.send_command(cmd)
    return jsonify({"success": ok, "target": target, "temperature": temp})


@app.route("/api/fan", methods=["POST"])
def fan() -> tuple[dict, int]:
    data = request.json or {}
    speed = int(data.get("speed", 255))
    if not 0 <= speed <= 255:
        return jsonify({"error": "Invalid fan speed"}), 400
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500
    ok = printer.send_command(f"M106 S{speed}")
    return jsonify({"success": ok, "speed": speed})


@app.route("/api/upload/stl", methods=["POST"])
def upload_stl() -> tuple[dict, int]:
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    uploaded = request.files["file"]
    if not uploaded.filename:
        return jsonify({"error": "Empty filename"}), 400
    material = str(request.form.get("material", _print_material["material"])).upper()
    nozzle_temp = int(request.form.get("nozzle_temp", MATERIAL_PRESETS.get(material, _print_material)["nozzle_temp"]))
    bed_temp = int(request.form.get("bed_temp", MATERIAL_PRESETS.get(material, _print_material)["bed_temp"]))
    safe_name = secure_filename(uploaded.filename)
    temp_dir = Path(tempfile.gettempdir())
    model_path = temp_dir / safe_name
    gcode_path = model_path.with_suffix(".gcode")
    uploaded.save(model_path)
    printer.print_file = safe_name
    global _last_gcode_path
    if model_path.suffix.lower() == ".gcode":
        _last_gcode_path = model_path
    else:
        ok = convert_stl_to_gcode(model_path, gcode_path)
        if not ok:
            return jsonify({"error": "Failed to convert STL"}), 500
        _last_gcode_path = gcode_path
    sent, lines = stream_gcode_to_printer(_last_gcode_path, nozzle_temp, bed_temp)
    return jsonify({
        "success": sent,
        "gcode_file": str(_last_gcode_path),
        "gcode_lines": lines,
        "sent_to_printer": sent,
        "nozzle_temp": nozzle_temp,
        "bed_temp": bed_temp,
    })


@app.route("/api/files")
def files() -> tuple[dict, int]:
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500
    files = printer.list_sd_files()
    return jsonify({"success": True, "files": files})


@app.route("/api/files/print", methods=["POST"])
def print_file() -> tuple[dict, int]:
    data = request.json or {}
    filename = str(data.get("filename", "")).strip()
    if not filename:
        return jsonify({"error": "filename is required"}), 400
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500
    ok = printer.print_sd_file(filename)
    return jsonify({"success": ok, "filename": filename})


@app.route("/api/home", methods=["POST"])
def home() -> tuple[dict, int]:
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500
    ok = printer.send_and_wait("G28", timeout=120)
    return jsonify({"success": ok})


@app.route("/api/calibrate/bed", methods=["POST"])
def calibrate_bed() -> tuple[dict, int]:
    if not printer.connected:
        return jsonify({"error": "Not connected"}), 500

    def _calibrate() -> None:
        printer.state = "calibrating"
        for x, y in [(10, 10), (190, 10), (190, 190), (10, 190), (100, 100)]:
            printer.send_and_wait("G1 Z5 F600", timeout=10)
            printer.send_and_wait(f"G1 X{x} Y{y} F3000", timeout=15)
            printer.send_and_wait("G1 Z0 F300", timeout=10)
            time.sleep(8)
        printer.send_and_wait("G1 Z10 F600", timeout=10)
        printer.state = "ready"

    threading.Thread(target=_calibrate, daemon=True).start()
    return jsonify({"success": True})


@app.route("/api/screen/status")
def screen_status() -> tuple[dict, int]:
    if not screen_controller:
        return jsonify({"error": "Screen not initialized"}), 500
    status = screen_controller.status
    return jsonify({
        "state": status.state.name,
        "extruder_temp": status.extruder_temp,
        "extruder_target": status.extruder_target,
        "bed_temp": status.bed_temp,
        "bed_target": status.bed_target,
        "position": {"x": status.position_x, "y": status.position_y, "z": status.position_z},
        "print_progress": status.print_progress,
        "print_file": status.print_file,
        "is_printing": status.is_printing,
    })


@app.before_request
def before_request() -> None:
    _sync_screen_status()


def init_screen() -> bool:
    global screen_controller
    try:
        screen_controller = PrinterScreenController()
        screen_controller.start()
        threading.Thread(target=_background_screen_sync, daemon=True).start()
        return True
    except Exception as exc:
        logger.error(f"Screen init failed: {exc}")
        return False


if __name__ == "__main__":
    logger.info("Starting screen interface")
    init_screen()
    if printer.connect():
        logger.info("Printer connected")
    else:
        logger.warning("Printer not connected")
    port = int(os.environ.get("SCREEN_INTERFACE_PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=True, use_reloader=False)
