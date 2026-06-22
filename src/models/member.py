from dataclasses import dataclass
from typing import Optional

from src.db import db_session


@dataclass
class Member:
    id: int
    email: str
    tier: str
    active: bool


def get_member_by_email(email):
    with db_session() as conn:
        row = conn.execute(
            "SELECT id, email, tier, active FROM members WHERE email = ?",
            (email,),
        ).fetchone()

    if not row:
        return None

    return Member(
        id=row["id"],
        email=row["email"],
        tier=row["tier"],
        active=bool(row["active"]),
    )
