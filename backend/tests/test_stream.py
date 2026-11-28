"""SSE price stream, feed and ticker selection tests."""

import asyncio
import json

import httpx2

from app import config
from db import connect, init_db
from market.cache import PriceCache
from market.factory import create_source
from market.feed import poll_once, run_feed
from market.massive import MassiveSource
from market.simulator import Simulator
from market.tickers import watched_tickers


def read_events(client, count):
    """Read the first `count` SSE data payloads from the price stream."""
    events = []
    with client.stream("GET", "/api/stream/prices") as response:
        assert response.headers["content-type"].startswith("text/event-stream")
        for line in response.iter_lines():
            if line.startswith("data:"):
                events.append(json.loads(line.removeprefix("data:")))
                if len(events) == count:
                    break
    return events


def test_stream_sends_all_default_tickers_with_required_fields(client):
    events = read_events(client, 10)
    assert {e["ticker"] for e in events} == {
        "AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "NVDA", "META", "JPM", "V", "NFLX",
    }  # fmt: skip
    assert set(events[0]) == {"ticker", "price", "previous_price", "timestamp", "direction"}
    assert events[0]["direction"] in {"up", "down", "flat"}


def test_stream_keeps_pushing_updates(client):
    events = read_events(client, 20)
    aapl = [e for e in events if e["ticker"] == "AAPL"]
    assert len(aapl) >= 2
    assert aapl[1]["previous_price"] == aapl[0]["price"]


async def test_poll_once_fills_cache():
    cache = PriceCache()
    await poll_once(Simulator(seed=1), cache, ["AAPL", "MSFT"])
    assert [u.ticker for u in cache.snapshot()] == ["AAPL", "MSFT"]


async def test_feed_survives_http_errors():
    calls = []

    def handler(request):
        calls.append(1)
        if len(calls) == 1:
            return httpx2.Response(429)
        return httpx2.Response(200, json={"tickers": [{"ticker": "AAPL", "day": {"c": 191.0}}]})

    client = httpx2.AsyncClient(base_url="https://x", transport=httpx2.MockTransport(handler))
    source = MassiveSource("k", interval=0.01, client=client)
    cache = PriceCache()
    task = asyncio.create_task(run_feed(source, cache, lambda: ["AAPL"]))
    await asyncio.sleep(0.2)
    task.cancel()
    assert len(calls) >= 2
    assert cache.get("AAPL").price == 191.0


def test_factory_selects_source_by_api_key():
    assert isinstance(create_source(None, 15), Simulator)
    assert isinstance(create_source("", 15), Simulator)
    massive = create_source("key", 7)
    assert isinstance(massive, MassiveSource) and massive.interval == 7


def test_watched_tickers_is_union_of_watchlist_and_positions(paths):
    init_db(config.db_path())
    conn = connect(config.db_path())
    with conn:
        conn.execute(
            "INSERT INTO positions (id, ticker, quantity, avg_cost, updated_at)"
            " VALUES ('p1', 'PYPL', 1, 60, 'now')"
        )
    conn.close()
    tickers = watched_tickers(config.db_path())
    assert "PYPL" in tickers and "AAPL" in tickers and len(tickers) == 11
