"""Portfolio value snapshots for the P&L chart."""

import asyncio
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path

from db import connect
from db.seed import DEFAULT_USER
from market.cache import PriceCache
from portfolio.valuation import total_value

SNAPSHOT_INTERVAL = 30.0


def record_snapshot(conn: sqlite3.Connection, cache: PriceCache, user_id: str = DEFAULT_USER) -> None:
    """Insert the current total value; the caller commits."""
    conn.execute(
        "INSERT INTO portfolio_snapshots (id, user_id, total_value, recorded_at) VALUES (?, ?, ?, ?)",
        (str(uuid.uuid4()), user_id, total_value(conn, cache, user_id), datetime.now(UTC).isoformat()),
    )


def get_history(conn: sqlite3.Connection, user_id: str = DEFAULT_USER) -> list[dict]:
    """All snapshots, oldest first."""
    rows = conn.execute(
        "SELECT total_value, recorded_at FROM portfolio_snapshots"
        " WHERE user_id = ? ORDER BY recorded_at",
        (user_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def snapshot_now(db_path: Path, cache: PriceCache) -> None:
    """Open a connection, record one snapshot and commit."""
    conn = connect(db_path)
    with conn:
        record_snapshot(conn, cache)
    conn.close()


async def run_snapshots(db_path: Path, cache: PriceCache, interval: float = SNAPSHOT_INTERVAL) -> None:
    """Record a snapshot immediately, then every `interval` seconds."""
    while True:
        snapshot_now(db_path, cache)
        await asyncio.sleep(interval)
