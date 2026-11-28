"""Market order execution at the current cache price."""

import sqlite3
import uuid
from datetime import UTC, datetime

from db.seed import DEFAULT_USER
from market.cache import PriceCache
from portfolio.snapshots import record_snapshot
from portfolio.valuation import get_cash

EPSILON = 1e-9


class TradeError(ValueError):
    """A trade failed validation; the message is safe to show the user."""


def execute_trade(
    conn: sqlite3.Connection,
    cache: PriceCache,
    ticker: str,
    side: str,
    quantity: float,
    user_id: str = DEFAULT_USER,
) -> dict:
    """Fill a market order at the cached price, then record a snapshot.

    Raises TradeError for a bad side or quantity, an unpriced ticker,
    insufficient cash or insufficient shares. Used by the REST route and
    the chat flow. Everything commits together or not at all.
    """
    ticker = ticker.strip().upper()
    if side not in ("buy", "sell"):
        raise TradeError(f"Invalid side '{side}': use 'buy' or 'sell'")
    if quantity <= 0:
        raise TradeError("Quantity must be greater than zero")
    update = cache.get(ticker)
    if update is None:
        raise TradeError(f"No price available for {ticker}; add it to the watchlist first")

    price = update.price
    with conn:
        cash = get_cash(conn, user_id)
        if side == "buy":
            cash = _buy(conn, user_id, ticker, quantity, price, cash)
        else:
            cash = _sell(conn, user_id, ticker, quantity, price, cash)
        conn.execute("UPDATE users_profile SET cash_balance = ? WHERE id = ?", (cash, user_id))
        trade = _log_trade(conn, user_id, ticker, side, quantity, price)
        record_snapshot(conn, cache, user_id)
    return {**trade, "cash_balance": cash}


def _position(conn: sqlite3.Connection, user_id: str, ticker: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT quantity, avg_cost FROM positions WHERE user_id = ? AND ticker = ?",
        (user_id, ticker),
    ).fetchone()


def _buy(conn, user_id: str, ticker: str, quantity: float, price: float, cash: float) -> float:
    cost = quantity * price
    if cost > cash + EPSILON:
        raise TradeError(f"Insufficient cash: need ${cost:,.2f}, have ${cash:,.2f}")
    held = _position(conn, user_id, ticker)
    now = datetime.now(UTC).isoformat()
    if held is None:
        conn.execute(
            "INSERT INTO positions (id, user_id, ticker, quantity, avg_cost, updated_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), user_id, ticker, quantity, price, now),
        )
    else:
        total = held["quantity"] + quantity
        avg = (held["quantity"] * held["avg_cost"] + cost) / total
        conn.execute(
            "UPDATE positions SET quantity = ?, avg_cost = ?, updated_at = ?"
            " WHERE user_id = ? AND ticker = ?",
            (total, avg, now, user_id, ticker),
        )
    return cash - cost


def _sell(conn, user_id: str, ticker: str, quantity: float, price: float, cash: float) -> float:
    held = _position(conn, user_id, ticker)
    owned = held["quantity"] if held else 0.0
    if quantity > owned + EPSILON:
        raise TradeError(f"Insufficient shares: want to sell {quantity:g} {ticker}, own {owned:g}")
    remaining = owned - quantity
    if remaining <= EPSILON:
        conn.execute("DELETE FROM positions WHERE user_id = ? AND ticker = ?", (user_id, ticker))
    else:
        conn.execute(
            "UPDATE positions SET quantity = ?, updated_at = ? WHERE user_id = ? AND ticker = ?",
            (remaining, datetime.now(UTC).isoformat(), user_id, ticker),
        )
    return cash + quantity * price


def _log_trade(conn, user_id: str, ticker: str, side: str, quantity: float, price: float) -> dict:
    trade = {
        "id": str(uuid.uuid4()),
        "ticker": ticker,
        "side": side,
        "quantity": quantity,
        "price": price,
        "executed_at": datetime.now(UTC).isoformat(),
    }
    conn.execute(
        "INSERT INTO trades (id, user_id, ticker, side, quantity, price, executed_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (trade["id"], user_id, ticker, side, quantity, price, trade["executed_at"]),
    )
    return trade
