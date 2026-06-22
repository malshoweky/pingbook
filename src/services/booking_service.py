"""Business logic for creating and cancelling bookings."""

from datetime import datetime, timedelta

import config
from src.db import db_session
from src.models.booking import find_booking_by_id, list_bookings_by_date
from src.models.member import get_member_by_email
from src.models.table import get_table_by_id
from src.services.availability import is_slot_available


def create_booking(table_id, player_name, date_str, start_time, player_email=None):
    """Book a table for one hour. Returns booking id and status."""
    table = get_table_by_id(table_id)
    if not table or not table.is_active:
        raise ValueError("Table not found or inactive")

    validate_booking_window(date_str, start_time)

    if not is_slot_available(table_id, date_str, start_time):
        raise ValueError("Slot not available")

    start_dt = _build_datetime(date_str, start_time)
    end_dt = start_dt + timedelta(minutes=config.SLOT_MINUTES)

    with db_session() as conn:
        cursor = conn.execute(
            """
            INSERT INTO bookings (table_id, player_name, player_email, start_time, end_time, status)
            VALUES (?, ?, ?, ?, ?, 'confirmed')
            """,
            (
                table_id,
                player_name,
                player_email,
                start_dt.isoformat(),
                end_dt.isoformat(),
            ),
        )
        booking_id = cursor.lastrowid

    return {"id": booking_id, "status": "confirmed"}


def cancel_booking(booking_id):
    """Mark a booking as cancelled."""
    booking = find_booking_by_id(booking_id)
    if not booking:
        raise ValueError("Booking not found")

    if booking.status == "cancelled":
        return {"id": booking_id, "status": "cancelled"}

    with db_session() as conn:
        conn.execute(
            "UPDATE bookings SET status = 'cancelled' WHERE id = ?",
            (booking_id,),
        )

    return {"id": booking_id, "status": "cancelled"}


def list_bookings(date_str):
    """Return all bookings on a date with table names."""
    return list_bookings_by_date(date_str)


def calculate_price(player_email, base_price=None):
    """Return price in GBP, applying member discount when applicable."""
    if base_price is None:
        base_price = config.BASE_PRICE_GBP

    if not player_email:
        return base_price

    member = get_member_by_email(player_email)
    if member and member.active:
        discount = config.MEMBER_DISCOUNT_PERCENT / 100
        return round(base_price * (1 - discount), 2)

    return base_price


def validate_booking_window(date_str, start_time):
    """Reject bookings outside configured opening hours."""
    hour = int(start_time.split(":")[0])
    if hour < config.OPEN_HOUR or hour >= config.CLOSE_HOUR:
        raise ValueError(
            f"Outside opening hours ({config.OPEN_HOUR:02d}:00–{config.CLOSE_HOUR:02d}:00)"
        )
    return True


def _build_datetime(date_str, start_time):
    return datetime.fromisoformat(f"{date_str}T{start_time}:00")
