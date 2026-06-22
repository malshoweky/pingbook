from dataclasses import dataclass
from typing import Optional

from src.db import db_session


@dataclass
class Table:
    id: int
    name: str
    location: Optional[str]
    is_active: bool


def get_all_tables(include_inactive=False):
    query = "SELECT id, name, location, is_active FROM tables"
    if not include_inactive:
        query += " WHERE is_active = 1"
    query += " ORDER BY id"

    with db_session() as conn:
        rows = conn.execute(query).fetchall()

    return [
        Table(
            id=row["id"],
            name=row["name"],
            location=row["location"],
            is_active=bool(row["is_active"]),
        )
        for row in rows
    ]


def get_table_by_id(table_id):
    with db_session() as conn:
        row = conn.execute(
            "SELECT id, name, location, is_active FROM tables WHERE id = ?",
            (table_id,),
        ).fetchone()

    if not row:
        return None

    return Table(
        id=row["id"],
        name=row["name"],
        location=row["location"],
        is_active=bool(row["is_active"]),
    )
