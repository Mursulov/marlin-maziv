import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

from stl_to_gcode import convert_stl_to_gcode


class StlToGcodeTests(unittest.TestCase):
    def test_ascii_stl_is_converted_to_gcode(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            stl_path = Path(tmp_dir) / "cube.stl"
            gcode_path = Path(tmp_dir) / "cube.gcode"
            stl_path.write_text(
                """solid cube
facet normal 0 0 1
  outer loop
    vertex 0 0 0
    vertex 10 0 0
    vertex 0 10 0
  endloop
endfacet
endsolid cube
""",
                encoding="utf-8",
            )

            result = convert_stl_to_gcode(stl_path, gcode_path)

            self.assertTrue(result)
            self.assertTrue(gcode_path.exists())
            content = gcode_path.read_text(encoding="utf-8")
            self.assertIn("; Generated from STL", content)
            self.assertIn("G1 X0.000 Y0.000 Z0.000", content)
            self.assertIn("G1 X10.000 Y0.000 Z0.000", content)

    def test_binary_stl_is_converted_to_gcode(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            stl_path = Path(tmp_dir) / "cube_bin.stl"
            gcode_path = Path(tmp_dir) / "cube_bin.gcode"
            header = b"binary_test" + b"\0" * (80 - len(b"binary_test"))
            triangle = struct.pack(
                "<3f3f3f3fH",
                0.0, 0.0, 1.0,
                0.0, 0.0, 0.0,
                10.0, 0.0, 0.0,
                0.0, 10.0, 0.0,
                0,
            )
            stl_path.write_bytes(header + struct.pack("<I", 1) + triangle)

            result = convert_stl_to_gcode(stl_path, gcode_path)

            self.assertTrue(result)
            self.assertTrue(gcode_path.exists())
            content = gcode_path.read_text(encoding="utf-8")
            self.assertIn("; Generated from STL", content)
            self.assertIn("G1 X0.000 Y0.000 Z0.000", content)

    def test_binary_stl_with_solid_header_is_converted_to_gcode(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            stl_path = Path(tmp_dir) / "solid_header.stl"
            gcode_path = Path(tmp_dir) / "solid_header.gcode"
            header = b"solid Shape0" + b"\0" * (80 - len(b"solid Shape0"))
            triangle = struct.pack(
                "<3f3f3f3fH",
                0.0, 0.0, 1.0,
                0.0, 0.0, 0.0,
                10.0, 0.0, 0.0,
                0.0, 10.0, 0.0,
                0,
            )
            stl_path.write_bytes(header + struct.pack("<I", 1) + triangle)

            result = convert_stl_to_gcode(stl_path, gcode_path)

            self.assertTrue(result)
            self.assertTrue(gcode_path.exists())
            content = gcode_path.read_text(encoding="utf-8")
            self.assertIn("G1 X0.000 Y0.000 Z0.000", content)

    def test_3mf_is_converted_to_gcode(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            three_mf_path = Path(tmp_dir) / "model.3mf"
            gcode_path = Path(tmp_dir) / "model.gcode"
            xml = '''<?xml version="1.0" encoding="UTF-8"?>
<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
  <resources>
    <object id="1" type="model">
      <mesh>
        <vertices>
          <vertex x="0" y="0" z="0" />
          <vertex x="10" y="0" z="0" />
          <vertex x="0" y="10" z="0" />
        </vertices>
      </mesh>
    </object>
  </resources>
</model>'''
            with zipfile.ZipFile(three_mf_path, 'w') as zf:
                zf.writestr('3D/3dmodel.model', xml)

            result = convert_stl_to_gcode(three_mf_path, gcode_path)

            self.assertTrue(result)
            self.assertTrue(gcode_path.exists())
            content = gcode_path.read_text(encoding="utf-8")
            self.assertIn("G1 X0.000 Y0.000 Z0.000", content)


if __name__ == "__main__":
    unittest.main()
