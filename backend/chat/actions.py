"""Execute the trades and watchlist changes requested by the LLM."""

import sqlite3
from pathlib import Path

from app import watchlist
from chat.schema import TradeAction, WatchlistChange
from market.cache import PriceCache
from portfolio.trading import TradeError, execute_trade


def apply_watchlist_changes(db_path: Path, changes: list[WatchlistChange]) -> list[dict]:
    """Apply each change; failures are reported per item, not raised."""
    return [_apply_change(db_path, c) for c in changes]


def _apply_change(db_path: Path, change: WatchlistChange) -> dict:
    result = {"ticker": change.ticker, "action": change.action, "ok": True, "error": None}
    try:
        ticker = watchlist.normalize_ticker(change.ticker)
    except ValueError as exc:
        return {**result, "ok": False, "error": str(exc)}
    result["ticker"] = ticker
    if change.action == "add":
        done, problem = watchlist.add_ticker(db_path, ticker), f"{ticker} is already on the watchlist"
    else:
        done, problem = watchlist.remove_ticker(db_path, ticker), f"{ticker} is not on the watchlist"
    return result if done else {**result, "ok": False, "error": problem}


def apply_trades(conn: sqlite3.Connection, cache: PriceCache, trades: list[TradeAction]) -> list[dict]:
    """Execute each trade through the shared trade function; failures are reported per item."""
    return [_apply_trade(conn, cache, t) for t in trades]


def _apply_trade(conn: sqlite3.Connection, cache: PriceCache, trade: TradeAction) -> dict:
    result = {
        "ticker": trade.ticker.strip().upper(),
        "side": trade.side,
        "quantity": trade.quantity,
        "ok": True,
        "price": None,
        "error": None,
    }
    try:
        filled = execute_trade(conn, cache, trade.ticker, trade.side, trade.quantity)
    except TradeError as exc:
        return {**result, "ok": False, "error": str(exc)}
    return {**result, "price": filled["price"]}
