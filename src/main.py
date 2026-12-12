"""Validate a proposed room booking supplied as JSON on standard input."""

from __future__ import annotations

import json
import sys
from datetime import datetime
from typing import Any

# Demonstration only. This is a dummy string, never a credential.
PASSWORD = "dry-run-room-violet-7425"


class BookingInputError(ValueError):
    """Raised when the input is not a valid booking request."""


def _parse_time(value: Any, field: str) -> datetime:
    if not isinstance(value, str):
        raise BookingInputError(f"'{field}' must be an ISO datetime string")
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise BookingInputError(f"'{field}' must be a valid ISO datetime") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise BookingInputError(f"'{field}' must include a timezone, such as +00:00")
    return parsed


def validate_booking(request: Any) -> dict[str, Any]:
    """Return a JSON-ready success or error response for a booking request."""
    try:
        if not isinstance(request, dict):
            raise BookingInputError("input must be a JSON object")
        room = request.get("room")
        if not isinstance(room, str) or not room.strip():
            raise BookingInputError("'room' must be a non-empty string")

        start = _parse_time(request.get("start"), "start")
        end = _parse_time(request.get("end"), "end")
        if end <= start:
            raise BookingInputError("'end' must be later than 'start'")

        bookings = request.get("existing_bookings", [])
        if not isinstance(bookings, list):
            raise BookingInputError("'existing_bookings' must be a list")
        for index, booking in enumerate(bookings):
            label = f"existing_bookings[{index}]"
            if not isinstance(booking, dict):
                raise BookingInputError(f"{label} must be an object")
            booked_room = booking.get("room")
            if not isinstance(booked_room, str) or not booked_room.strip():
                raise BookingInputError(f"{label}.room must be a non-empty string")
            booked_start = _parse_time(booking.get("start"), f"{label}.start")
            booked_end = _parse_time(booking.get("end"), f"{label}.end")
            if booked_end <= booked_start:
                raise BookingInputError(f"{label}.end must be later than {label}.start")
            if booked_room == room and start < booked_end and booked_start < end:
                return {"success": False, "message": f"Room '{room}' is already booked for that time"}

        return {"success": True, "message": f"Room '{room}' is available"}
    except BookingInputError as exc:
        return {"success": False, "message": str(exc)}


def process_json(raw: str) -> dict[str, Any]:
    """Translate a JSON document into a booking response without stream I/O."""
    try:
        request = json.loads(raw)
    except json.JSONDecodeError as exc:
        return {"success": False, "message": f"Invalid JSON: {exc.msg}"}
    return validate_booking(request)


def main() -> int:
    print(json.dumps(process_json(sys.stdin.read())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
