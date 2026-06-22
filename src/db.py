import sqlite3
from contextlib import contextmanager

import config


def get_connection():
    conn = sqlite3.connect(config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def db_session():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with db_session() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tables (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                location TEXT,
                is_active INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY,
                table_id INTEGER NOT NULL,
                player_name TEXT NOT NULL,
                player_email TEXT,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                status TEXT DEFAULT 'confirmed',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (table_id) REFERENCES tables(id)
            );

            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                tier TEXT DEFAULT 'standard',
                active INTEGER DEFAULT 1
            );
            """
        )

        count = conn.execute("SELECT COUNT(*) FROM tables").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO tables (name, location) VALUES (?, ?)",
                [
                    ("Table 1", "Hall A"),
                    ("Table 2", "Hall A"),
                    ("Table 3", "Hall B"),
                    ("Table 4", "Hall B"),
                ],
            )
