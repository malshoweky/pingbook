from flask import Blueprint, jsonify, request

from src.auth import verify_api_key
from src.models.booking import find_booking_by_id
from src.models.table import get_all_tables, get_table_by_id
from src.services.availability import get_open_slots
from src.services.booking_service import (
    calculate_price,
    cancel_booking,
    create_booking,
)

api = Blueprint("api", __name__)


def _require_api_key():
    if not verify_api_key(request.headers):
        return jsonify({"error": "Invalid or missing API key"}), 401
    return None


@api.route("/tables", methods=["GET"])
def list_tables():
    err = _require_api_key()
    if err:
        return err

    tables = get_all_tables()
    return jsonify(
        [
            {"id": t.id, "name": t.name, "location": t.location}
            for t in tables
        ]
    )


@api.route("/tables/<int:table_id>/slots", methods=["GET"])
def table_slots(table_id):
    err = _require_api_key()
    if err:
        return err

    date_str = request.args.get("date")
    if not date_str:
        return jsonify({"error": "date query param required (YYYY-MM-DD)"}), 400

    table = get_table_by_id(table_id)
    if not table:
        return jsonify({"error": "Table not found"}), 404

    slots = get_open_slots(table_id, date_str)
    return jsonify({"table_id": table_id, "date": date_str, "slots": slots})


@api.route("/bookings", methods=["POST"])
def book_table():
    err = _require_api_key()
    if err:
        return err

    data = request.get_json(silent=True) or {}
    required = ["table_id", "player_name", "date", "start_time"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    try:
        result = create_booking(
            table_id=data["table_id"],
            player_name=data["player_name"],
            date_str=data["date"],
            start_time=data["start_time"],
            player_email=data.get("player_email"),
        )
        price = calculate_price(data.get("player_email"))
        result["price_gbp"] = price
        return jsonify(result), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api.route("/bookings/<int:booking_id>", methods=["DELETE"])
def delete_booking(booking_id):
    err = _require_api_key()
    if err:
        return err

    try:
        result = cancel_booking(booking_id)
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404


@api.route("/bookings/<int:booking_id>", methods=["GET"])
def get_booking(booking_id):
    err = _require_api_key()
    if err:
        return err

    booking = find_booking_by_id(booking_id)
    if not booking:
        return jsonify({"error": "Not found"}), 404

    return jsonify(
        {
            "id": booking.id,
            "table_id": booking.table_id,
            "player_name": booking.player_name,
            "player_email": booking.player_email,
            "start_time": booking.start_time,
            "end_time": booking.end_time,
            "status": booking.status,
        }
    )
