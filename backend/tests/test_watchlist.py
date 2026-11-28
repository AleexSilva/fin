"""Watchlist route and function tests."""

import asyncio

import pytest

from app import config, watchlist
from market.tickers import watched_tickers


@pytest.fixture(autouse=True)
def idle_feed(monkeypatch):
    """Stop the live feed so the price cache only holds what a test puts in it."""

    async def never_polls(*args):
        await asyncio.Event().wait()

    monkeypatch.setattr("app.main.run_feed", never_polls)


DEFAULTS = ["AAPL", "AMZN", "GOOGL", "JPM", "META", "MSFT", "NFLX", "NVDA", "TSLA", "V"]


def tickers(client) -> list[str]:
    return sorted(e["ticker"] for e in client.get("/api/watchlist").json())


def test_get_returns_seeded_tickers_with_price_fields(client):
    response = client.get("/api/watchlist")
    assert response.status_code == 200
    entries = response.json()
    assert sorted(e["ticker"] for e in entries) == DEFAULTS
    assert set(entries[0]) == {"ticker", "price", "previous_price", "timestamp", "direction"}


def test_get_has_null_prices_until_priced(client):
    entry = client.get("/api/watchlist").json()[0]
    assert entry["price"] is None


def test_get_includes_cached_price(client):
    client.app.state.price_cache.update("AAPL", 190.5)
    entry = next(e for e in client.get("/api/watchlist").json() if e["ticker"] == "AAPL")
    assert entry["price"] == 190.5
    assert entry["direction"] == "flat"


def test_add_returns_201_and_appears_in_list(client):
    response = client.post("/api/watchlist", json={"ticker": "PYPL"})
    assert response.status_code == 201
    assert response.json() == {"ticker": "PYPL"}
    assert "PYPL" in tickers(client)


def test_add_normalizes_case_and_whitespace(client):
    response = client.post("/api/watchlist", json={"ticker": " pypl "})
    assert response.json() == {"ticker": "PYPL"}


def test_add_duplicate_returns_409_and_keeps_one_entry(client):
    response = client.post("/api/watchlist", json={"ticker": "aapl"})
    assert response.status_code == 409
    assert tickers(client).count("AAPL") == 1


@pytest.mark.parametrize("body", [{"ticker": ""}, {"ticker": "TOO-LONG!"}, {"ticker": "1ABC"}, {}])
def test_add_invalid_returns_422(client, body):
    assert client.post("/api/watchlist", json=body).status_code == 422


def test_added_ticker_is_tracked_by_the_feed(client):
    client.post("/api/watchlist", json={"ticker": "PYPL"})
    assert "PYPL" in watched_tickers(config.db_path())


def test_delete_removes_ticker(client):
    response = client.delete("/api/watchlist/aapl")
    assert response.status_code == 200
    assert response.json() == {"ticker": "AAPL"}
    assert "AAPL" not in tickers(client)


def test_delete_unknown_returns_404(client):
    assert client.delete("/api/watchlist/ZZZZ").status_code == 404


def test_delete_twice_returns_404_second_time(client):
    assert client.delete("/api/watchlist/V").status_code == 200
    assert client.delete("/api/watchlist/V").status_code == 404


def test_functions_report_whether_they_changed_anything(client):
    db = config.db_path()
    assert watchlist.add_ticker(db, "PYPL") is True
    assert watchlist.add_ticker(db, "PYPL") is False
    assert watchlist.remove_ticker(db, "PYPL") is True
    assert watchlist.remove_ticker(db, "PYPL") is False


def test_normalize_ticker_rejects_invalid():
    assert watchlist.normalize_ticker(" brk.b ") == "BRK.B"
    with pytest.raises(ValueError):
        watchlist.normalize_ticker("not a ticker")
