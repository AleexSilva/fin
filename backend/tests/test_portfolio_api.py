"""Portfolio REST endpoint tests."""

import time

import pytest


@pytest.fixture
def priced(client):
    """Client whose cache holds a fixed AAPL price of 100."""
    client.app.state.price_cache.update("AAPL", 100.0)
    return client


def trade(client, **body):
    return client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "buy", **body})


def test_fresh_portfolio_is_all_cash(client):
    data = client.get("/api/portfolio").json()
    assert data == {"cash_balance": 10000.0, "total_value": 10000.0, "unrealized_pnl": 0.0, "positions": []}


def test_buy_then_portfolio_reflects_position(priced):
    response = trade(priced)
    assert response.status_code == 200
    assert response.json()["cash_balance"] == 9000.0
    data = priced.get("/api/portfolio").json()
    position = data["positions"][0]
    assert position["ticker"] == "AAPL" and position["quantity"] == 10
    assert set(position) >= {"avg_cost", "current_price", "market_value", "unrealized_pnl", "pnl_percent"}
    assert data["total_value"] == pytest.approx(10000.0, abs=50)


def test_sell_returns_cash(priced):
    trade(priced)
    response = trade(priced, side="sell", quantity=10)
    assert response.status_code == 200
    assert priced.get("/api/portfolio").json()["positions"] == []


def test_oversell_returns_400_with_message(priced):
    response = trade(priced, side="sell", quantity=1)
    assert response.status_code == 400
    assert "Insufficient shares" in response.json()["detail"]


def test_insufficient_cash_returns_400(priced):
    response = trade(priced, quantity=1000)
    assert response.status_code == 400
    assert "Insufficient cash" in response.json()["detail"]


def test_unpriced_ticker_returns_400(client):
    response = client.post("/api/portfolio/trade", json={"ticker": "ZZZZ", "quantity": 1, "side": "buy"})
    assert response.status_code == 400


@pytest.mark.parametrize("body", [{"quantity": 0}, {"quantity": -5}, {"side": "hold"}, {"ticker": ""}])
def test_malformed_request_returns_422(priced, body):
    assert trade(priced, **body).status_code == 422


def test_history_has_startup_snapshot_and_one_per_trade(priced):
    time.sleep(0.1)
    trade(priced)
    values = [s["total_value"] for s in priced.get("/api/portfolio/history").json()]
    assert len(values) == 2
    assert values[0] == 10000.0
