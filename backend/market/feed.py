"""Background feed: polls a market data source and fills the price cache."""

import asyncio
import logging
from collections.abc import Callable

import httpx2

from market.cache import PriceCache
from market.source import MarketDataSource

log = logging.getLogger(__name__)


async def poll_once(source: MarketDataSource, cache: PriceCache, tickers: list[str]) -> None:
    """Fetch prices for the tickers and store them in the cache."""
    for ticker, price in (await source.fetch_prices(tickers)).items():
        cache.update(ticker, price)


async def run_feed(
    source: MarketDataSource,
    cache: PriceCache,
    get_tickers: Callable[[], list[str]],
) -> None:
    """Poll forever at the source interval; tickers are re-read every tick.

    HTTP failures (rate limits, outages) are logged and retried next tick.
    """
    while True:
        tickers = get_tickers()
        if tickers:
            try:
                await poll_once(source, cache, tickers)
            except httpx2.HTTPError as exc:
                log.warning("Market data poll failed: %s", exc)
        await asyncio.sleep(source.interval)
