import unittest

from pathlib import Path

from simple_console_ui import build_move_command
from terminal_printer_control import get_bed_center, parse_stl_paths, resolve_temperature_profile


class TerminalPrinterControlTests(unittest.TestCase):
    def test_parse_stl_paths_supports_multiple_files(self) -> None:
        self.assertEqual(
            parse_stl_paths("model1.stl, model2.stl model3.stl"),
            ["model1.stl", "model2.stl", "model3.stl"],
        )

    def test_resolve_temperature_profile_returns_expected_defaults(self) -> None:
        self.assertEqual(resolve_temperature_profile("PLA"), (200, 60))
        self.assertEqual(resolve_temperature_profile("ABS"), (235, 100))
        self.assertEqual(resolve_temperature_profile("PETG"), (240, 85))

    def test_build_move_command_uses_relative_motion(self) -> None:
        self.assertEqual(build_move_command("X", 10), "G91\nG1 X10 F1200\nG90")

    def test_get_bed_center_reads_marlin_config_values(self) -> None:
        config_path = Path(__file__).resolve().parent.parent / "Marlin" / "Configuration.h"
        self.assertEqual(get_bed_center(config_path), (100.0, 100.0))


if __name__ == "__main__":
    unittest.main()
