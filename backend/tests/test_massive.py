"""Massive response parsing and client tests."""

import httpx2
import pytest

from market.massive import BASE_URL, MassiveSource, parse_snapshot
from market.source import MarketDataSource

PAYLOAD = {
    "status": "OK",
    "count": 4,
    "tickers": [
        {"ticker": "AAPL", "lastTrade": {"p": 191.25, "t": 1}, "min": {"c": 191.0}, "day": {"c": 190.0}},
        {"ticker": "MSFT", "min": {"c": 420.5}, "day": {"c": 419.0}},
        {"ticker": "TSLA", "day": {"c": 250.1}, "prevDay": {"c": 248.0}},
        {"ticker": "NOPE", "day": {"c": 0}, "prevDay": {"c": 10.0}},
    ],
}  # fmt: skip


def test_parse_prefers_last_trade_then_minute_then_day():
    prices = parse_snapshot(PAYLOAD)
    assert prices == {"AAPL": 191.25, "MSFT": 420.5, "TSLA": 250.1}


def test_parse_skips_tickers_without_price():
    assert "NOPE" not in parse_snapshot(PAYLOAD)


def test_parse_empty_payload():
    assert parse_snapshot({"status": "OK"}) == {}


def make_source(handler) -> MassiveSource:
    client = httpx2.AsyncClient(base_url=BASE_URL, transport=httpx2.MockTransport(handler))
    return MassiveSource("key123", interval=15.0, client=client)


def test_is_a_market_data_source():
    assert isinstance(make_source(lambda r: None), MarketDataSource)


async def test_fetch_sends_auth_and_tickers_and_parses():
    seen = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen["auth"] = request.headers["authorization"]
        seen["tickers"] = request.url.params["tickers"]
        seen["path"] = request.url.path
        return httpx2.Response(200, json=PAYLOAD)

    prices = await make_source(handler).fetch_prices(["AAPL", "MSFT"])
    assert seen == {
        "auth": "Bearer key123",
        "tickers": "AAPL,MSFT",
        "path": "/v2/snapshot/locale/us/markets/stocks/tickers",
    }
    assert prices["AAPL"] == 191.25


async def test_fetch_raises_on_http_error():
    source = make_source(lambda r: httpx2.Response(401, json={"status": "ERROR"}))
    with pytest.raises(httpx2.HTTPStatusError):
        await source.fetch_prices(["AAPL"])
