#!/usr/bin/env python3
"""Terminal control for Marlin printers."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import threading
import time
from pathlib import Path
from typing import Optional

import glob

from printer_comm import PrinterSerial, detect_serial_port
from stl_to_gcode import convert_stl_to_gcode


def parse_stl_paths(raw: str) -> list[str]:
    if not raw or not raw.strip():
        return []
    return [part for part in re.split(r"[\s,;]+", raw.strip()) if part]


def resolve_temperature_profile(profile: str) -> tuple[int, int]:
    profiles = {
        "PLA": (200, 60),
        "ABS": (235, 100),
        "PETG": (240, 85),
    }
    return profiles.get(profile.upper(), (200, 60))


class PrinterController:
    def __init__(self, port: str, baudrate: int = 115200):
        self.printer = PrinterSerial(port, baudrate)
        self.connected = False

    def connect(self) -> bool:
        self.connected = self.printer.connect()
        return self.connected

    def disconnect(self) -> None:
        self.printer.disconnect()
        self.connected = False

    def send(self, command: str) -> bool:
        if not self.connected:
            return False
        return self.printer.send_command(command)

    def send_and_wait(self, command: str, timeout: float = 0.5) -> str:
        if not self.send(command):
            return ""
        time.sleep(timeout)
        return self.read_available()

    def read_available(self) -> str:
        if not self.printer.serial or not self.printer.serial.in_waiting:
            return ""
        try:
            return self.printer.serial.read(self.printer.serial.in_waiting).decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def status(self) -> dict:
        temp = self.printer.get_temperature()
        endstops = self.printer.get_endstops()
        return {
            "connected": self.connected,
            "temperature": temp,
            "endstops": endstops,
        }

    def temperature_bar(self) -> str:
        if not self.connected:
            return "[offline]"
        info = self.status().get("temperature", {})
        nozzle = info.get("extruder", "?")
        bed = info.get("bed", "?")
        return f"Nozzle: {nozzle}C | Bed: {bed}C"

    def home(self) -> None:
        self.printer.send_and_wait("G28", timeout=120)

    def move(self, axis: str, distance: float) -> None:
        if axis.upper() not in ["X", "Y", "Z"]:
            return
        self.printer.send_and_wait("G91", timeout=10)
        self.printer.send_and_wait(f"G1 {axis.upper()}{distance} F1200", timeout=60)
        self.printer.send_and_wait("G90", timeout=10)

    def center_bed(self, x: Optional[float] = None, y: Optional[float] = None) -> None:
        x = x if x is not None else 100.0
        y = y if y is not None else 100.0
        self.printer.send_and_wait("G90", timeout=10)
        self.printer.send_and_wait(f"G1 X{x} Y{y} F1200", timeout=60)

    def preheat(self, temp: int, bed: int) -> None:
        self.printer.send_and_wait(f"M104 S{temp}", timeout=20)
        self.printer.send_and_wait(f"M140 S{bed}", timeout=20)

    def print_file(self, path: str) -> None:
        file_path = Path(path)
        if not file_path.exists():
            return
        self.printer.send_and_wait("G28", timeout=120)
        self.center_bed()
        for line in file_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith(";"):
                continue
            self.printer.send_and_wait(line, timeout=20)

    def print_stl(self, stl_path: str, output_path: Optional[str] = None, preheat: bool = True, nozzle_temp: int = 200, bed_temp: int = 60) -> bool:
        input_path = Path(stl_path)
        if not input_path.exists():
            print(f"STL file not found: {input_path}", file=sys.stderr)
            return False
        out_path = Path(output_path) if output_path else input_path.with_suffix('.gcode')
        if not convert_stl_to_gcode(input_path, out_path):
            return False
        if preheat:
            self.preheat(nozzle_temp, bed_temp)
            time.sleep(2)
        self.home()
        self.center_bed()
        self.print_file(str(out_path))
        return True


def interactive_loop(controller: PrinterController) -> None:
    print("\nTerminal printer control")
    print("1) status")
    print("2) home")
    print("3) move")
    print("4) center bed")
    print("5) preheat")
    print("6) print G-code file")
    print("7) print STL file")
    print("8) show temperature")
    print("9) send raw G-code")
    print("0) quit")

    while True:
        try:
            cmd = input("printer> ").strip()
        except KeyboardInterrupt:
            print("\nBye")
            break
        if not cmd:
            continue
        if cmd in {"0", "quit", "exit"}:
            break
        if cmd == "1":
            print(json.dumps(controller.status(), indent=2))
        elif cmd == "2":
            controller.home()
            print("Homing sent")
        elif cmd == "3":
            axis = input("Axis [X/Y/Z]: ").strip().upper() or "X"
            distance = float(input("Distance [mm]: ").strip() or "10")
            controller.move(axis, distance)
            print(f"Move sent: {axis}{distance}")
        elif cmd == "4":
            x = float(input("X center [mm]: ").strip() or "100")
            y = float(input("Y center [mm]: ").strip() or "100")
            controller.center_bed(x, y)
            print(f"Center bed sent to X{x} Y{y}")
        elif cmd == "5":
            temp = int(input("Nozzle temp [C]: ").strip() or "200")
            bed = int(input("Bed temp [C]: ").strip() or "60")
            controller.preheat(temp, bed)
            print("Preheat sent")
        elif cmd == "6":
            path = input("G-code file path: ").strip()
            if path:
                controller.print_file(path)
                print(f"Print command sent for {path}")
        elif cmd == "7":
            stl_input = input("STL path(s), comma-separated: ").strip()
            if stl_input:
                paths = parse_stl_paths(stl_input)
                profile = input("Material profile [PLA/ABS/PETG] (default PLA): ").strip().upper() or "PLA"
                nozzle_temp, bed_temp = resolve_temperature_profile(profile)
                controller.print_stl(paths[0], nozzle_temp=nozzle_temp, bed_temp=bed_temp)
        elif cmd == "8":
            print(controller.temperature_bar())
        elif cmd == "9":
            custom = input("G-code: ").strip()
            if custom:
                controller.send(custom)
                print("Command sent")
        else:
            controller.send(cmd)
            print("Command sent")


def main() -> int:
    parser = argparse.ArgumentParser(description="Simple terminal controller for a 3D printer")
    parser.add_argument("--port", default=None, help="Serial port")
    parser.add_argument("--baudrate", type=int, default=115200)
    parser.add_argument("--auto", action="store_true", help="Auto-detect serial port")
    parser.add_argument("--stl", help="STL file to convert and send to the printer")
    parser.add_argument("--material", default="PLA", help="Material profile: PLA/ABS/PETG")
    parser.add_argument("--no-preheat", action="store_true", help="Skip preheating before sending the print")
    args = parser.parse_args()
    port = args.port
    if args.auto or not port:
        port = detect_serial_port(args.port)
    if not port:
        print("No serial port found. Try --port /dev/ttyUSB0 or --auto", file=sys.stderr)
        return 1
    controller = PrinterController(port, args.baudrate)
    if not controller.connect():
        return 1
    try:
        if args.stl:
            nozzle_temp, bed_temp = resolve_temperature_profile(args.material)
            controller.print_stl(args.stl, preheat=not args.no_preheat, nozzle_temp=nozzle_temp, bed_temp=bed_temp)
        else:
            interactive_loop(controller)
    finally:
        controller.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
