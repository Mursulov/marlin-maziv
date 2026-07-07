#!/usr/bin/env python3
"""Simple USB serial bridge for printer debug output."""

from __future__ import annotations

import argparse
import sys
import time

import serial


class UsbDisplayBridge:
    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 1.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser: serial.Serial | None = None

    def connect(self) -> bool:
        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=self.timeout, write_timeout=self.timeout)
            time.sleep(2)
            return True
        except Exception as exc:
            print(f"Connection failed: {exc}", file=sys.stderr)
            return False

    def read_loop(self) -> None:
        if not self.ser:
            return
        while True:
            try:
                if self.ser.in_waiting:
                    line = self.ser.readline().decode("utf-8", errors="ignore").strip()
                    if line:
                        print(f"[USB] {line}")
                else:
                    time.sleep(0.01)
            except KeyboardInterrupt:
                break
            except Exception:
                time.sleep(0.1)

    def send_message(self, text: str) -> bool:
        if not self.ser:
            return False
        try:
            self.ser.write((text + "\n").encode("utf-8"))
            self.ser.flush()
            return True
        except Exception:
            return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Simple USB display bridge")
    parser.add_argument("--port", default="/dev/tty.usbserial-A9ALT7RR", help="Serial port")
    parser.add_argument("--baudrate", type=int, default=115200)
    parser.add_argument("--message", help="Send a test message to printer")
    args = parser.parse_args()
    bridge = UsbDisplayBridge(args.port, args.baudrate)
    if not bridge.connect():
        return 1
    if args.message:
        if bridge.send_message(args.message):
            print(f"Sent: {args.message}")
            return 0
        print("Failed to send message", file=sys.stderr)
        return 1
    print("Listening for USB data. Press Ctrl+C to stop.")
    bridge.read_loop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
