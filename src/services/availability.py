"""Check table availability for booking slots."""

from datetime import datetime

import config
from src.models.booking import find_bookings_for_table


def get_open_slots(table_id, date_str):
    """Return available start times (HH:MM) for a table on a given date."""
    bookings = find_bookings_for_table(table_id, date_str)
    booked_starts = {
        _parse_time(b.start_time) for b in bookings if b.status != "cancelled"
    }

    slots = []
    hour = config.OPEN_HOUR
    while hour < config.CLOSE_HOUR:
        start = f"{hour:02d}:00"
        if start not in booked_starts:
            slots.append(start)
        hour += config.SLOT_MINUTES // 60

    return slots


def is_slot_available(table_id, date_str, start_time):
    """Return True if the slot is free."""
    return start_time in get_open_slots(table_id, date_str)


def _parse_time(iso_datetime):
    """Extract HH:MM from a stored ISO datetime string."""
    dt = datetime.fromisoformat(iso_datetime.replace("Z", ""))
    return dt.strftime("%H:%M")
