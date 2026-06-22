# PingBook

Table tennis table booking for a community sports hall.

## Features

- Web UI to browse tables and book hourly slots
- REST API (API key required)
- Admin CLI for front-desk staff
- SQLite database with automatic setup on first run
- 10% discount for registered members

## Requirements

- Python 3.10+

## Setup

From the project root (`pingbook/`):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

No separate database install is needed. SQLite is included with Python.

## Run the web app

```powershell
python -m src.app
```

Open http://127.0.0.1:5000

On first start, the app creates:

- `data/pingbook.db` — SQLite database file
- Tables: `tables`, `bookings`, `members`
- Four sample tables (Table 1–4 in Hall A/B)

To reset the database, stop the app, delete `data/pingbook.db`, and start again.

## Admin CLI

```powershell
python -m src.cli.admin list --date 2026-06-15
python -m src.cli.admin book --table 1 --date 2026-06-15 --time 10:00 --name "Alex"
python -m src.cli.admin cancel --id 1
```

Default admin password: `admin123`  
Override with environment variable: `PINGBOOK_ADMIN_PASSWORD`

## REST API

All `/api/*` routes require header: `X-API-Key: dev-key-change-me`

```powershell
curl -H "X-API-Key: dev-key-change-me" http://127.0.0.1:5000/api/tables
curl -H "X-API-Key: dev-key-change-me" "http://127.0.0.1:5000/api/tables/1/slots?date=2026-06-15"
```

Override API key with: `PINGBOOK_API_KEY`

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/tables` | List active tables |
| GET | `/api/tables/:id/slots?date=YYYY-MM-DD` | Available slots |
| POST | `/api/bookings` | Create booking |
| GET | `/api/bookings/:id` | Get booking |
| DELETE | `/api/bookings/:id` | Cancel booking |

## Configuration

Environment variables (all optional):

| Variable | Default | Purpose |
|----------|---------|---------|
| `PINGBOOK_API_KEY` | `dev-key-change-me` | API authentication |
| `PINGBOOK_ADMIN_PASSWORD` | `admin123` | CLI authentication |
| `PINGBOOK_SECRET_KEY` | dev secret | Flask session signing |

Opening hours and pricing are in `config.py` (8:00–22:00, £12/hour, 10% member discount).

## Tests

```powershell
python -m unittest discover -s tests
```

## Project layout

```
pingbook/
├── config.py           # Settings
├── requirements.txt
├── data/               # Created at runtime (SQLite DB)
├── src/
│   ├── app.py          # Flask web app entry point
│   ├── auth.py
│   ├── db.py           # Schema + connection helpers
│   ├── api/routes.py   # REST API
│   ├── cli/admin.py    # Admin CLI
│   ├── models/         # Data access
│   ├── services/       # Business logic
│   ├── templates/
│   └── static/
└── tests/
```
