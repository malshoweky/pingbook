#!/usr/bin/env python3
"""
PingBook admin CLI — manage bookings from the front desk.

Usage:
  python -m src.cli.admin list --date 2024-06-15
  python -m src.cli.admin book --table 1 --date 2024-06-15 --time 10:00 --name "Alex"
  python -m src.cli.admin cancel --id 3
"""

import argparse
import getpass
import sys

from src.auth import verify_admin_password
from src.db import init_db
from src.services.booking_service import cancel_booking, create_booking, list_bookings


def main():
    init_db()
    parser = argparse.ArgumentParser(description="PingBook admin CLI")
    parser.add_argument("--password", help="Admin password (or enter interactively)")

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List bookings for a date").add_argument(
        "--date", required=True, help="YYYY-MM-DD"
    )

    book_p = sub.add_parser("book", help="Create a booking")
    book_p.add_argument("--table", type=int, required=True)
    book_p.add_argument("--date", required=True)
    book_p.add_argument("--time", required=True, help="HH:MM")
    book_p.add_argument("--name", required=True)
    book_p.add_argument("--email", default=None)

    sub.add_parser("cancel", help="Cancel a booking").add_argument(
        "--id", type=int, required=True
    )

    args = parser.parse_args()

    password = args.password or getpass.getpass("Admin password: ")
    if not verify_admin_password(password):
        print("Access denied.", file=sys.stderr)
        sys.exit(1)

    if args.command == "list":
        rows = list_bookings(args.date)
        if not rows:
            print("No bookings.")
            return
        for row in rows:
            print(
                f"#{row['id']} {row['table_name']} {row['start_time']} "
                f"{row['player_name']} [{row['status']}]"
            )

    elif args.command == "book":
        try:
            result = create_booking(
                table_id=args.table,
                player_name=args.name,
                date_str=args.date,
                start_time=args.time,
                player_email=args.email,
            )
            print(f"Booked: id={result['id']}")
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "cancel":
        try:
            result = cancel_booking(args.id)
            print(f"Cancelled booking #{result['id']}")
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
