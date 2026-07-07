import io
from unittest.mock import patch

import printer_interface


def test_upload_gcode_sends_file_directly():
    client = printer_interface.app.test_client()
    gcode_content = "G1 X10\nM104 S200\n"

    with patch.object(printer_interface.printer, "connected", True), patch.object(
        printer_interface.printer, "send_command", return_value=True
    ) as send_mock:
        response = client.post(
            "/api/upload/stl",
            data={"file": (io.BytesIO(gcode_content.encode("utf-8")), "model.gcode")},
            content_type="multipart/form-data",
        )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["success"] is True
    assert payload["sent_to_printer"] is True
    assert send_mock.call_count >= 2
