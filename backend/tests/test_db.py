"""Database lazy initialization and seed tests."""

from app import config
from db import connect, init_db

TABLES = {
    "users_profile", "watchlist", "positions",
    "trades", "portfolio_snapshots", "chat_messages",
}  # fmt: skip


def test_fresh_init_creates_all_tables(paths):
    init_db(config.db_path())
    conn = connect(config.db_path())
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert TABLES <= names


def test_fresh_init_seeds_user_and_watchlist(paths):
    init_db(config.db_path())
    conn = connect(config.db_path())
    cash = conn.execute("SELECT cash_balance FROM users_profile WHERE id='default'").fetchone()
    tickers = [r["ticker"] for r in conn.execute("SELECT ticker FROM watchlist ORDER BY ticker")]
    assert cash["cash_balance"] == 10000.0
    assert tickers == sorted(
        ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "NVDA", "META", "JPM", "V", "NFLX"]
    )


def test_init_is_idempotent_and_keeps_user_changes(paths):
    init_db(config.db_path())
    conn = connect(config.db_path())
    with conn:
        conn.execute("DELETE FROM watchlist WHERE ticker='AAPL'")
        conn.execute("UPDATE users_profile SET cash_balance=500 WHERE id='default'")
    conn.close()

    init_db(config.db_path())
    conn = connect(config.db_path())
    count = conn.execute("SELECT COUNT(*) FROM watchlist").fetchone()[0]
    cash = conn.execute("SELECT cash_balance FROM users_profile").fetchone()[0]
    assert (count, cash) == (9, 500.0)
