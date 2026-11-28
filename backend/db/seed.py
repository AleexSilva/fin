"""Default seed data: one user with cash and a ten ticker watchlist."""

import sqlite3
import uuid
from datetime import UTC, datetime

DEFAULT_USER = "default"
DEFAULT_CASH = 10000.0
DEFAULT_TICKERS = [
    "AAPL", "GOOGL", "MSFT", "AMZN", "TSLA",
    "NVDA", "META", "JPM", "V", "NFLX",
]  # fmt: skip


def seed_defaults(conn: sqlite3.Connection) -> None:
    """Insert the default user and watchlist unless the user already exists.

    Seeding the watchlist only with a new user means tickers the user later
    removes are never re-added on restart.
    """
    now = datetime.now(UTC).isoformat()
    created = conn.execute(
        "INSERT OR IGNORE INTO users_profile (id, cash_balance, created_at)"
        " VALUES (?, ?, ?)",
        (DEFAULT_USER, DEFAULT_CASH, now),
    ).rowcount
    if created:
        conn.executemany(
            "INSERT INTO watchlist (id, user_id, ticker, added_at)"
            " VALUES (?, ?, ?, ?)",
            [(str(uuid.uuid4()), DEFAULT_USER, t, now) for t in DEFAULT_TICKERS],
        )
