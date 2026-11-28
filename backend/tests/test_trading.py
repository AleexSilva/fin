"""Trade execution, valuation and snapshot tests."""

import pytest

from app import config
from db import connect, init_db
from market.cache import PriceCache
from portfolio.snapshots import get_history, snapshot_now
from portfolio.trading import TradeError, execute_trade
from portfolio.valuation import get_cash, get_portfolio


@pytest.fixture
def env(paths):
    """Seeded connection plus a cache priced at AAPL 100, MSFT 400."""
    init_db(config.db_path())
    cache = PriceCache()
    cache.update("AAPL", 100.0)
    cache.update("MSFT", 400.0)
    conn = connect(config.db_path())
    yield conn, cache
    conn.close()


def test_buy_creates_position_and_reduces_cash(env):
    conn, cache = env
    trade = execute_trade(conn, cache, "aapl", "buy", 10)
    portfolio = get_portfolio(conn, cache)
    assert trade["ticker"] == "AAPL" and trade["price"] == 100.0
    assert get_cash(conn) == 9000.0
    assert portfolio["positions"][0]["quantity"] == 10
    assert portfolio["total_value"] == 10000.0


def test_buy_more_averages_cost(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 10)
    cache.update("AAPL", 120.0)
    execute_trade(conn, cache, "AAPL", "buy", 10)
    position = get_portfolio(conn, cache)["positions"][0]
    assert position["quantity"] == 20
    assert position["avg_cost"] == 110.0


def test_fractional_shares(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 0.5)
    assert get_cash(conn) == 9950.0
    execute_trade(conn, cache, "AAPL", "sell", 0.25)
    assert get_portfolio(conn, cache)["positions"][0]["quantity"] == 0.25


def test_partial_sell_keeps_avg_cost_and_adds_cash(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 10)
    cache.update("AAPL", 110.0)
    execute_trade(conn, cache, "AAPL", "sell", 4)
    position = get_portfolio(conn, cache)["positions"][0]
    assert (position["quantity"], position["avg_cost"]) == (6, 100.0)
    assert get_cash(conn) == 9000.0 + 440.0


def test_full_sell_removes_position(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 10)
    execute_trade(conn, cache, "AAPL", "sell", 10)
    assert get_portfolio(conn, cache)["positions"] == []
    assert get_cash(conn) == 10000.0


def test_sell_at_a_loss_realizes_loss_in_cash(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 10)
    cache.update("AAPL", 90.0)
    portfolio = get_portfolio(conn, cache)
    assert portfolio["unrealized_pnl"] == -100.0
    assert portfolio["positions"][0]["pnl_percent"] == -10.0
    execute_trade(conn, cache, "AAPL", "sell", 10)
    assert get_cash(conn) == 9900.0


def test_oversell_rejected_without_changes(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 5)
    with pytest.raises(TradeError, match="Insufficient shares"):
        execute_trade(conn, cache, "AAPL", "sell", 6)
    assert get_portfolio(conn, cache)["positions"][0]["quantity"] == 5
    assert get_cash(conn) == 9500.0


def test_sell_without_position_rejected(env):
    conn, cache = env
    with pytest.raises(TradeError, match="Insufficient shares"):
        execute_trade(conn, cache, "AAPL", "sell", 1)


def test_insufficient_cash_rejected_without_changes(env):
    conn, cache = env
    with pytest.raises(TradeError, match="Insufficient cash"):
        execute_trade(conn, cache, "MSFT", "buy", 26)
    assert get_cash(conn) == 10000.0
    assert get_portfolio(conn, cache)["positions"] == []
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0


def test_spending_exactly_all_cash_is_allowed(env):
    conn, cache = env
    execute_trade(conn, cache, "MSFT", "buy", 25)
    assert get_cash(conn) == 0.0


@pytest.mark.parametrize(
    ("ticker", "side", "quantity", "message"),
    [
        ("AAPL", "buy", 0, "greater than zero"),
        ("AAPL", "buy", -1, "greater than zero"),
        ("AAPL", "hold", 1, "Invalid side"),
        ("ZZZZ", "buy", 1, "No price available"),
    ],
)
def test_invalid_requests_rejected(env, ticker, side, quantity, message):
    conn, cache = env
    with pytest.raises(TradeError, match=message):
        execute_trade(conn, cache, ticker, side, quantity)


def test_trades_are_logged(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 2)
    execute_trade(conn, cache, "AAPL", "sell", 1)
    rows = conn.execute("SELECT side, quantity, price FROM trades ORDER BY executed_at").fetchall()
    assert [tuple(r) for r in rows] == [("buy", 2, 100.0), ("sell", 1, 100.0)]


def test_snapshot_recorded_after_each_trade(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 10)
    cache.update("AAPL", 110.0)
    execute_trade(conn, cache, "AAPL", "sell", 5)
    values = [s["total_value"] for s in get_history(conn)]
    assert values == [10000.0, 10100.0]


def test_failed_trade_records_no_snapshot(env):
    conn, cache = env
    with pytest.raises(TradeError):
        execute_trade(conn, cache, "MSFT", "buy", 100)
    assert get_history(conn) == []


def test_unpriced_position_valued_at_cost(env):
    conn, cache = env
    execute_trade(conn, cache, "AAPL", "buy", 10)
    assert get_portfolio(conn, PriceCache())["total_value"] == 10000.0


def test_snapshot_now_persists_current_value(env):
    conn, cache = env
    snapshot_now(config.db_path(), cache)
    assert get_history(conn)[0]["total_value"] == 10000.0
