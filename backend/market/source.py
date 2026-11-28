"""Abstract market data source shared by the simulator and Massive client."""

from abc import ABC, abstractmethod


class MarketDataSource(ABC):
    """Produces the latest price for a set of tickers.

    The feed calls fetch_prices every `interval` seconds and writes the
    result to the price cache, so all downstream code is source agnostic.
    """

    interval: float

    @abstractmethod
    async def fetch_prices(self, tickers: list[str]) -> dict[str, float]:
        """Return the latest price for each ticker that has one."""
