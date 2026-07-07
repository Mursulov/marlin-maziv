from unittest.mock import patch

import printer_interface


def test_list_sd_files_endpoint_returns_files():
    client = printer_interface.app.test_client()

    with patch.object(printer_interface.printer, "list_sd_files", return_value=["model.gcode", "benchy.gcode"]):
        response = client.get("/api/files")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["success"] is True
    assert payload["files"] == ["model.gcode", "benchy.gcode"]


def test_print_sd_file_endpoint_uses_selected_filename():
    client = printer_interface.app.test_client()

    with patch.object(printer_interface.printer, "print_sd_file", return_value=True) as print_mock:
        response = client.post(
            "/api/files/print",
            json={"filename": "model.gcode"},
        )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["success"] is True
    print_mock.assert_called_once_with("model.gcode")
