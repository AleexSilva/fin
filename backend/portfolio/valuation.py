"""Portfolio valuation at current cache prices."""

import sqlite3

from db.seed import DEFAULT_USER
from market.cache import PriceCache


def get_cash(conn: sqlite3.Connection, user_id: str = DEFAULT_USER) -> float:
    """Current cash balance."""
    row = conn.execute("SELECT cash_balance FROM users_profile WHERE id = ?", (user_id,)).fetchone()
    return row["cash_balance"]


def get_positions(conn: sqlite3.Connection, cache: PriceCache, user_id: str = DEFAULT_USER) -> list[dict]:
    """Positions valued at the cache price, falling back to average cost."""
    rows = conn.execute(
        "SELECT ticker, quantity, avg_cost FROM positions WHERE user_id = ? ORDER BY ticker",
        (user_id,),
    ).fetchall()
    return [_value_position(r, cache) for r in rows]


def _value_position(row: sqlite3.Row, cache: PriceCache) -> dict:
    update = cache.get(row["ticker"])
    price = update.price if update else row["avg_cost"]
    cost = row["quantity"] * row["avg_cost"]
    value = row["quantity"] * price
    return {
        "ticker": row["ticker"],
        "quantity": row["quantity"],
        "avg_cost": row["avg_cost"],
        "current_price": price,
        "market_value": value,
        "unrealized_pnl": value - cost,
        "pnl_percent": (value - cost) / cost * 100 if cost else 0.0,
    }


def get_portfolio(conn: sqlite3.Connection, cache: PriceCache, user_id: str = DEFAULT_USER) -> dict:
    """Cash, positions, total value and total unrealized P&L."""
    positions = get_positions(conn, cache, user_id)
    cash = get_cash(conn, user_id)
    market_value = sum(p["market_value"] for p in positions)
    return {
        "cash_balance": cash,
        "total_value": cash + market_value,
        "unrealized_pnl": sum(p["unrealized_pnl"] for p in positions),
        "positions": positions,
    }


def total_value(conn: sqlite3.Connection, cache: PriceCache, user_id: str = DEFAULT_USER) -> float:
    """Cash plus market value of all positions."""
    return get_portfolio(conn, cache, user_id)["total_value"]
