#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
./.venv/bin/python terminal_printer_control.py --auto "$@"
