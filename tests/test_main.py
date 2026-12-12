import json
import subprocess
import sys
import unittest
from pathlib import Path

from src.main import process_json, validate_booking


class ValidateBookingTests(unittest.TestCase):
    def setUp(self):
        self.request = {
            "room": "A",
            "start": "2026-11-06T10:00:00+00:00",
            "end": "2026-11-06T11:00:00+00:00",
            "existing_bookings": [],
        }

    def test_available_room_succeeds(self):
        self.assertTrue(validate_booking(self.request)["success"])

    def test_overlapping_booking_is_rejected(self):
        self.request["existing_bookings"] = [{
            "room": "A",
            "start": "2026-11-06T10:30:00+00:00",
            "end": "2026-11-06T11:30:00+00:00",
        }]
        result = validate_booking(self.request)
        self.assertFalse(result["success"])
        self.assertIn("already booked", result["message"])

    def test_adjacent_booking_is_allowed(self):
        self.request["existing_bookings"] = [{
            "room": "A",
            "start": "2026-11-06T09:00:00+00:00",
            "end": "2026-11-06T10:00:00+00:00",
        }]
        self.assertTrue(validate_booking(self.request)["success"])

    def test_booking_starting_at_requested_end_is_allowed(self):
        self.request["existing_bookings"] = [{
            "room": "A",
            "start": "2026-11-06T11:00:00Z",
            "end": "2026-11-06T12:00:00Z",
        }]
        self.assertTrue(validate_booking(self.request)["success"])

    def test_same_time_at_different_offset_conflicts(self):
        self.request["existing_bookings"] = [{
            "room": "A",
            "start": "2026-11-06T15:00:00+05:00",
            "end": "2026-11-06T16:00:00+05:00",
        }]
        result = validate_booking(self.request)
        self.assertFalse(result["success"])
        self.assertIn("already booked", result["message"])

    def test_empty_json_input(self):
        self.assertEqual(
            process_json(""),
            {"success": False, "message": "Invalid JSON: Expecting value"},
        )

    def test_invalid_time_returns_clear_error(self):
        self.request["start"] = "tomorrow morning"
        result = validate_booking(self.request)
        self.assertFalse(result["success"])
        self.assertIn("valid ISO datetime", result["message"])

    def test_cli_handles_malformed_json(self):
        script = Path(__file__).resolve().parents[1] / "src" / "main.py"
        result = subprocess.run(
            [sys.executable, str(script)], input="{bad", text=True,
            capture_output=True, check=True,
        )
        response = json.loads(result.stdout)
        self.assertFalse(response["success"])
        self.assertIn("Invalid JSON", response["message"])


if __name__ == "__main__":
    unittest.main()
