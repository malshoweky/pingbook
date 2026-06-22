from dataclasses import dataclass
from typing import Optional

from src.db import db_session


@dataclass
class Booking:
    id: int
    table_id: int
    player_name: str
    player_email: Optional[str]
    start_time: str
    end_time: str
    status: str


def find_bookings_for_table(table_id, date_prefix):
    """Return bookings on a given date (YYYY-MM-DD prefix match)."""
    with db_session() as conn:
        rows = conn.execute(
            """
            SELECT id, table_id, player_name, player_email,
                   start_time, end_time, status
            FROM bookings
            WHERE table_id = ? AND start_time LIKE ?
            ORDER BY start_time
            """,
            (table_id, f"{date_prefix}%"),
        ).fetchall()

    return [_row_to_booking(row) for row in rows]


def find_booking_by_id(booking_id):
    with db_session() as conn:
        row = conn.execute(
            """
            SELECT id, table_id, player_name, player_email,
                   start_time, end_time, status
            FROM bookings WHERE id = ?
            """,
            (booking_id,),
        ).fetchone()

    if not row:
        return None
    return _row_to_booking(row)


def list_bookings_by_date(date_str):
    """Return all bookings on a date, joined with table name."""
    with db_session() as conn:
        rows = conn.execute(
            """
            SELECT b.id, b.table_id, t.name AS table_name,
                   b.player_name, b.player_email,
                   b.start_time, b.end_time, b.status
            FROM bookings b
            JOIN tables t ON t.id = b.table_id
            WHERE b.start_time LIKE ?
            ORDER BY b.start_time
            """,
            (f"{date_str}%",),
        ).fetchall()

    return [dict(row) for row in rows]


def _row_to_booking(row):
    return Booking(
        id=row["id"],
        table_id=row["table_id"],
        player_name=row["player_name"],
        player_email=row["player_email"],
        start_time=row["start_time"],
        end_time=row["end_time"],
        status=row["status"],
    )
