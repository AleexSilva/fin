"""Watchlist operations, reusable by the REST routes and the chat flow.

The market data feed re-reads the watchlist table on every tick, so adding
a ticker here is all that is needed for it to be priced.
"""

import re
import uuid
from datetime import UTC, datetime
from pathlib import Path

from db import connect
from db.seed import DEFAULT_USER
from market.cache import PriceCache

TICKER_PATTERN = re.compile(r"[A-Z][A-Z0-9.]{0,9}")


def normalize_ticker(raw: str) -> str:
    """Trim and uppercase a ticker; raise ValueError if it is not a valid symbol."""
    ticker = raw.strip().upper()
    if not TICKER_PATTERN.fullmatch(ticker):
        raise ValueError(f"Invalid ticker: {raw!r}")
    return ticker


def list_watchlist(db_path: Path, cache: PriceCache) -> list[dict]:
    """Watchlist tickers in the order added, each with its latest price.

    Price fields are null until the feed has priced the ticker.
    """
    conn = connect(db_path)
    rows = conn.execute(
        "SELECT ticker FROM watchlist WHERE user_id = ? ORDER BY added_at, ticker",
        (DEFAULT_USER,),
    ).fetchall()
    conn.close()
    return [_entry(r["ticker"], cache) for r in rows]


def add_ticker(db_path: Path, ticker: str) -> bool:
    """Add a normalized ticker; return False if it was already on the watchlist."""
    conn = connect(db_path)
    with conn:
        added = conn.execute(
            "INSERT OR IGNORE INTO watchlist (id, user_id, ticker, added_at)"
            " VALUES (?, ?, ?, ?)",
            (str(uuid.uuid4()), DEFAULT_USER, ticker, datetime.now(UTC).isoformat()),
        ).rowcount
    conn.close()
    return bool(added)


def remove_ticker(db_path: Path, ticker: str) -> bool:
    """Remove a normalized ticker; return False if it was not on the watchlist."""
    conn = connect(db_path)
    with conn:
        removed = conn.execute(
            "DELETE FROM watchlist WHERE user_id = ? AND ticker = ?",
            (DEFAULT_USER, ticker),
        ).rowcount
    conn.close()
    return bool(removed)


def _entry(ticker: str, cache: PriceCache) -> dict:
    update = cache.get(ticker)
    if update is None:
        return {
            "ticker": ticker,
            "price": None,
            "previous_price": None,
            "timestamp": None,
            "direction": None,
        }
    return update.to_dict()
