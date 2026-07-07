#!/usr/bin/env python3
"""Shared helper utilities for Marlin printer serial communication."""

from __future__ import annotations

import glob
import logging
import os
import re
import threading
import time
from pathlib import Path
from queue import Queue
from typing import Optional

import serial

logger = logging.getLogger(__name__)

SERIAL_PORT_PATTERNS = [
    "/dev/tty.usbserial*",
    "/dev/ttyUSB*",
    "/dev/cu.usbserial*",
    "/dev/cu.usbmodem*",
]

MATERIAL_PRESETS = {
    "PLA":  {"nozzle_temp": 200, "bed_temp": 60},
    "PETG": {"nozzle_temp": 240, "bed_temp": 85},
    "ABS":  {"nozzle_temp": 235, "bed_temp": 100},
}


def get_serial_port_candidates() -> list[str]:
    candidates = []
    for pattern in SERIAL_PORT_PATTERNS:
        candidates.extend(glob.glob(pattern))
    seen = set()
    ordered = []
    for port in sorted(set(candidates)):
        if port in seen:
            continue
        seen.add(port)
        ordered.append(port)

    tty_ports = [p for p in ordered if p.startswith("/dev/tty")]
    cu_ports = [p for p in ordered if p.startswith("/dev/cu")]
    return tty_ports + cu_ports


def detect_serial_port(explicit_port: Optional[str] = None) -> Optional[str]:
    if explicit_port:
        return explicit_port
    ports = get_serial_port_candidates()
    return ports[0] if ports else None


def get_default_baudrate() -> int:
    value = os.environ.get("MARLIN_BAUDRATE", "115200")
    try:
        return int(value)
    except ValueError:
        return 115200


def iter_gcode_commands(gcode_path: Path) -> list[str]:
    if not gcode_path.exists():
        return []

    commands: list[str] = []
    for raw_line in gcode_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith(";") or line.startswith("("):
            continue
        if ";" in line:
            line = line.split(";", 1)[0].strip()
        if not line:
            continue
        commands.append(line)
    return commands


class PrinterSerial:
    def __init__(self, port: Optional[str] = None, baudrate: int = 115200, timeout: float = 1.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial: Optional[serial.Serial] = None
        self.connected = False
        self.response_queue: Queue[str] = Queue()
        self.current_temp = {"extruder": 0.0, "extruder_target": 0.0, "bed": 0.0, "bed_target": 0.0}
        self.endstops = {"x_min": "L", "y_min": "L", "z_min": "L"}
        self.state = "disconnected"
        self.print_progress = 0
        self.print_file = ""
        self.is_printing = False
        self._send_lock = threading.Lock()
        self._ok_event = threading.Event()
        self._reader_thread: Optional[threading.Thread] = None

    def connect(self) -> bool:
        port_candidates = []
        if self.port:
            port_candidates.append(self.port)
        for port in get_serial_port_candidates():
            if port not in port_candidates:
                port_candidates.append(port)

        if not port_candidates:
            self.connected = False
            self.state = "disconnected"
            logger.error("No serial port found for printer")
            return False

        last_error = None
        for port in port_candidates:
            self.port = port
            for baudrate in list(dict.fromkeys([self.baudrate, 115200, 250000])):
                try:
                    self.serial = serial.Serial(port, baudrate, timeout=self.timeout, write_timeout=self.timeout)
                    self.baudrate = baudrate
                    self.connected = True
                    self.state = "ready"
                    time.sleep(2)
                    self._clear_buffer()
                    self._reader_thread = threading.Thread(target=self._read_loop, daemon=True)
                    self._reader_thread.start()
                    logger.info(f"Connected to {port} at {baudrate}")
                    return True
                except Exception as exc:
                    last_error = exc
                    try:
                        if self.serial:
                            self.serial.close()
                    except Exception:
                        pass
                    self.serial = None

        self.connected = False
        self.state = "disconnected"
        logger.error(f"Connection error: {last_error}")
        return False

    def disconnect(self) -> None:
        self.connected = False
        if self.serial:
            try:
                self.serial.close()
            except Exception:
                pass
        self.serial = None
        self.is_printing = False
        self.print_progress = 0
        self.print_file = ""
        self.state = "disconnected"

    def _clear_buffer(self) -> None:
        if self.serial is None:
            return
        while self.serial.in_waiting:
            self.serial.readline()

    def _read_loop(self) -> None:
        while self.connected and self.serial:
            try:
                if self.serial.in_waiting:
                    raw = self.serial.readline()
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    self.response_queue.put(line)
                    self._parse_response(line)
                    lower = line.lower()
                    if lower.startswith("ok") or lower.startswith("error"):
                        self._ok_event.set()
                else:
                    time.sleep(0.005)
            except Exception:
                time.sleep(0.05)

    def _parse_response(self, line: str) -> None:
        line = line.strip()
        if not line:
            return
        if line.lower().startswith("ok") or line.lower().startswith("error"):
            return

        if "T:" in line or "B:" in line:
            m = re.search(r"T:(-?\d+\.?\d*)\s*/\s*(-?\d+\.?\d*)", line)
            if m:
                self.current_temp["extruder"] = float(m.group(1))
                self.current_temp["extruder_target"] = float(m.group(2))
            m = re.search(r"B:(-?\d+\.?\d*)\s*/\s*(-?\d+\.?\d*)", line)
            if m:
                self.current_temp["bed"] = float(m.group(1))
                self.current_temp["bed_target"] = float(m.group(2))
        elif "x_min:" in line or "y_min:" in line or "z_min:" in line:
            parts = line.split()
            for part in parts:
                if ":" not in part:
                    continue
                key, val = part.split(":", 1)
                if key in self.endstops:
                    self.endstops[key] = val

    def drain_responses(self) -> list[str]:
        lines: list[str] = []
        while not self.response_queue.empty():
            lines.append(self.response_queue.get_nowait())
        return lines

    def send_command(self, cmd: str, wait_ok: bool = False, timeout: float = 10.0) -> bool:
        if not self.connected or self.serial is None:
            return False

        cmd_text = str(cmd).strip()
        if not cmd_text:
            return True

        if "\n" in cmd_text:
            parts = [part.strip() for part in cmd_text.splitlines() if part.strip()]
            if not parts:
                return True
            for part in parts[:-1]:
                if not self.send_command(part, wait_ok=False, timeout=timeout):
                    return False
            return self.send_command(parts[-1], wait_ok=wait_ok, timeout=timeout)

        try:
            with self._send_lock:
                if wait_ok:
                    self._ok_event.clear()
                payload = (cmd_text + "\r\n").encode("utf-8")
                self.serial.write(payload)
                self.serial.flush()
                if wait_ok:
                    return self._ok_event.wait(timeout=timeout)
            return True
        except Exception:
            return False

    def send_and_wait(self, cmd: str, timeout: float = 10.0) -> bool:
        return self.send_command(cmd, wait_ok=True, timeout=timeout)

    def get_temperature(self) -> dict:
        if not self.connected:
            return self.current_temp
        self.send_command("M105")
        time.sleep(0.4)
        return self.current_temp

    def get_endstops(self) -> dict:
        if not self.connected:
            return self.endstops
        self.send_command("M119")
        time.sleep(0.4)
        return self.endstops

    def list_sd_files(self) -> list[str]:
        if not self.connected:
            return []
        self.send_command("M20")
        time.sleep(0.8)
        lines = self.drain_responses()
        files: list[str] = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            lower = line.lower()
            if lower.startswith("begin") or lower.startswith("end") or lower.startswith("ok"):
                continue
            if line.startswith("//"):
                line = line[2:].strip()
            if line.startswith("/"):
                line = line.rsplit("/", 1)[-1]
            if "." in line and not line.lower().startswith("error"):
                files.append(line)
        return files

    def print_sd_file(self, filename: str) -> bool:
        if not self.connected:
            return False
        safe_name = str(filename).replace('"', '\\"')
        if not self.send_command("M21"):
            return False
        time.sleep(0.3)
        if not self.send_command(f'M23 "{safe_name}"'):
            return False
        return self.send_command("M24")
