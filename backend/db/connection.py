"""SQLite connection helper and lazy database initialization."""

import sqlite3
from pathlib import Path

from db.seed import seed_defaults

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def connect(db_path: Path) -> sqlite3.Connection:
    """Open a connection that returns rows addressable by column name."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    """Create the database file, tables and default data if missing.

    Safe to call on every start: tables use IF NOT EXISTS and seeding only
    happens when the default user does not exist yet.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = connect(db_path)
    with conn:
        conn.executescript(SCHEMA_PATH.read_text())
        seed_defaults(conn)
    conn.close()
