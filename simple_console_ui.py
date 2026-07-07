#!/usr/bin/env python3
"""Простой консольный интерфейс для управления принтером."""

from __future__ import annotations

import os
import sys
import time
import tty
import termios
from typing import Optional

from terminal_printer_control import PrinterController, detect_serial_port


def build_move_command(axis: str, distance: float) -> str:
    return f"G91\nG1 {axis}{distance} F1200\nG90"


class ConsoleUI:
    def __init__(self, controller: PrinterController):
        self.controller = controller

    def clear(self) -> None:
        os.system('cls' if os.name == 'nt' else 'clear')

    def render(self) -> None:
        self.clear()
        print("=== Simple Printer Console UI ===")
        print("1. Status")
        print("2. Home")
        print("3. Center bed")
        print("4. Preheat PLA")
        print("5. Preheat ABS")
        print("6. Print STL")
        print("7. Exit")
        print()
        print("Temperature:")
        print(self.controller.temperature_bar())
        print()
        print("Press Enter to refresh, or choose an action")

    def show(self) -> None:
        while True:
            self.render()
            choice = input("Choose: ").strip()
            if choice == '1':
                print(self.controller.status())
                input("Press Enter to continue...")
            elif choice == '2':
                self.controller.home()
                print("Home sent")
                input("Press Enter to continue...")
            elif choice == '3':
                self.controller.center_bed()
                print("Center bed sent")
                input("Press Enter to continue...")
            elif choice == '4':
                self.controller.preheat(200, 60)
                print("PLA preheat sent")
                input("Press Enter to continue...")
            elif choice == '5':
                self.controller.preheat(235, 100)
                print("ABS preheat sent")
                input("Press Enter to continue...")
            elif choice == '6':
                stl_path = input("STL path: ").strip()
                if stl_path:
                    self.controller.print_stl(stl_path)
                input("Press Enter to continue...")
            elif choice == '7':
                break
            else:
                time.sleep(0.2)


class CalibrationUI:
    def __init__(self, controller: PrinterController):
        self.controller = controller
        self.selected_axis = "X"
        self.distance = 10.0
        self.running = True

    def _getch(self) -> str:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch

    def render(self) -> None:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=== Calibration UI ===")
        print("Arrows: move selection")
        print("Enter: run selected action")
        print("q: quit")
        print()
        print(f"Axis: {self.selected_axis} | Step: {self.distance} mm")
        print("1. Move +")
        print("2. Move -")
        print("3. Home")
        print("4. Centerbed")
        print("5. Preheat PLA")
        print()

    def run(self) -> None:
        while self.running:
            self.render()
            key = self._getch()
            if key == 'q':
                self.running = False
            elif key == '\x1b':
                seq = self._getch() + self._getch()
                if seq == '[A':
                    self.selected_axis = "Z" if self.selected_axis == "Y" else "Y" if self.selected_axis == "X" else "X"
                elif seq == '[B':
                    self.selected_axis = "X" if self.selected_axis == "Y" else "Y" if self.selected_axis == "Z" else "Z"
                elif seq == '[C':
                    self.distance = min(100.0, self.distance + 5.0)
                elif seq == '[D':
                    self.distance = max(1.0, self.distance - 5.0)
            elif key == '\r':
                if self.selected_axis in {"X", "Y", "Z"}:
                    self.controller.send(build_move_command(self.selected_axis, self.distance))
                elif self.selected_axis == "H":
                    self.controller.home()
            elif key == '1':
                self.controller.send(build_move_command(self.selected_axis, self.distance))
            elif key == '2':
                self.controller.send(build_move_command(self.selected_axis, -self.distance))
            elif key == '3':
                self.controller.home()
            elif key == '4':
                self.controller.center_bed()
            elif key == '5':
                self.controller.preheat(200, 60)


def main() -> int:
    port = detect_serial_port(None)
    if not port:
        print("No serial port found")
        return 1

    controller = PrinterController(port, 115200)
    if not controller.connect():
        return 1

    try:
        if len(sys.argv) > 1 and sys.argv[1] == "--calibrate":
            CalibrationUI(controller).run()
        else:
            ConsoleUI(controller).show()
    finally:
        controller.disconnect()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
