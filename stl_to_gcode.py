#!/usr/bin/env python3
"""Примитивный конвертер STL -> G-code для простых моделей."""

from __future__ import annotations

import argparse
import re
import struct
import sys
import zipfile
from pathlib import Path
from typing import List, Tuple
import xml.etree.ElementTree as ET


def _parse_ascii_stl(path: Path) -> List[Tuple[float, float, float]]:
    vertices: List[Tuple[float, float, float]] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"vertex\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)", line.strip())
        if m:
            vertices.append(tuple(float(x) for x in m.groups()))
    return vertices


def _parse_binary_stl(path: Path) -> List[Tuple[float, float, float]]:
    data = path.read_bytes()
    if len(data) < 84:
        return []

    vertices: List[Tuple[float, float, float]] = []
    try:
        face_count = struct.unpack_from("<I", data, 80)[0]
    except struct.error:
        return []

    offset = 84
    for _ in range(face_count):
        if offset + 50 > len(data):
            break
        try:
            v1 = struct.unpack_from("<3f", data, offset + 12)
            v2 = struct.unpack_from("<3f", data, offset + 24)
            v3 = struct.unpack_from("<3f", data, offset + 36)
        except struct.error:
            break
        vertices.extend([v1, v2, v3])
        offset += 50
    return vertices


def _parse_3mf_vertices(path: Path) -> List[Tuple[float, float, float]]:
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            model_name = next((name for name in names if name.endswith(".model")), None)
            if not model_name:
                return []
            data = zf.read(model_name)
            root = ET.fromstring(data)
            ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
            vertices = []
            for vertex in root.findall('.//m:vertex', ns):
                coords = [float(vertex.attrib.get(k, "0")) for k in ("x", "y", "z")]
                vertices.append(tuple(coords))
            return vertices
    except Exception:
        return []


def _read_stl_vertices(path: Path) -> List[Tuple[float, float, float]]:
    if path.suffix.lower() == ".3mf":
        vertices = _parse_3mf_vertices(path)
        if vertices:
            return vertices
    vertices = _parse_ascii_stl(path)
    if vertices:
        return vertices
    return _parse_binary_stl(path)


def convert_stl_to_gcode(input_path: Path, output_path: Path) -> bool:
    vertices = _read_stl_vertices(input_path)
    if not vertices:
        print(f"No vertices found in {input_path}", file=sys.stderr)
        return False

    lines = [
        "; Generated from STL",
        "G21 ; millimeter units",
        "G90 ; absolute positioning",
        "M82 ; absolute extrusion",
        "G28 ; home all",
    ]

    for idx, (x, y, z) in enumerate(vertices[:20]):
        lines.append(f"G1 X{x:.3f} Y{y:.3f} Z{z:.3f} F1200")

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a simple ASCII STL file to G-code")
    parser.add_argument("input", type=Path, help="Input STL file")
    parser.add_argument("output", type=Path, nargs="?", help="Output G-code file")
    args = parser.parse_args()

    if args.output is None:
        args.output = args.input.with_suffix(".gcode")

    ok = convert_stl_to_gcode(args.input, args.output)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
