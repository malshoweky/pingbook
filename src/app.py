import os

from flask import Flask, render_template, request, redirect, url_for, flash

import config
from src.api.routes import api
from src.db import init_db
from src.models.table import get_all_tables, get_table_by_id
from src.services.availability import get_open_slots
from src.services.booking_service import create_booking


def create_app():
    base = os.path.dirname(__file__)
    app = Flask(
        __name__,
        template_folder=os.path.join(base, "templates"),
        static_folder=os.path.join(base, "static"),
    )
    app.secret_key = os.environ.get("PINGBOOK_SECRET_KEY", "pingbook-dev-secret")

    os.makedirs(os.path.join(config.BASE_DIR, "data"), exist_ok=True)
    init_db()

    app.register_blueprint(api, url_prefix="/api")

    @app.route("/")
    def index():
        tables = get_all_tables()
        return render_template("index.html", tables=tables)

    @app.route("/book", methods=["GET", "POST"])
    def book():
        tables = get_all_tables()
        date_str = request.args.get("date") or request.form.get("date", "")
        table_id = request.args.get("table_id", type=int) or request.form.get(
            "table_id", type=int
        )

        selected_table = get_table_by_id(table_id) if table_id else None
        open_slots = []
        if date_str and selected_table:
            open_slots = get_open_slots(selected_table.id, date_str)

        if request.method == "POST":
            try:
                create_booking(
                    table_id=int(request.form["table_id"]),
                    player_name=request.form["player_name"],
                    date_str=request.form["date"],
                    start_time=request.form["start_time"],
                    player_email=request.form.get("player_email") or None,
                )
                flash("Booking confirmed!", "success")
                return redirect(url_for("index"))
            except ValueError as exc:
                flash(str(exc), "error")

        return render_template(
            "book.html",
            tables=tables,
            date_str=date_str,
            selected_table=selected_table,
            open_slots=open_slots,
        )

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
