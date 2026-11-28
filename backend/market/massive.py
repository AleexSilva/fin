"""Massive (formerly Polygon.io) REST client: polls stock snapshots."""

import httpx2

from market.source import MarketDataSource

BASE_URL = "https://api.massive.com"
SNAPSHOT_PATH = "/v2/snapshot/locale/us/markets/stocks/tickers"


def parse_snapshot(payload: dict) -> dict[str, float]:
    """Extract {ticker: price} from a snapshot response.

    Uses the last trade when the plan includes it, otherwise the latest
    minute bar close, then the day close. Tickers with no price are skipped.
    """
    prices = {}
    for item in payload.get("tickers", []):
        price = _price_of(item)
        if price:
            prices[item["ticker"]] = float(price)
    return prices


def _price_of(item: dict) -> float | None:
    for bar, key in (("lastTrade", "p"), ("min", "c"), ("day", "c")):
        value = (item.get(bar) or {}).get(key)
        if value:
            return value
    return None


class MassiveSource(MarketDataSource):
    """Polls the snapshot endpoint for the union of watched tickers."""

    def __init__(
        self,
        api_key: str,
        interval: float = 15.0,
        client: httpx2.AsyncClient | None = None,
    ) -> None:
        self.interval = interval
        self._client = client or httpx2.AsyncClient(base_url=BASE_URL, timeout=10.0)
        self._headers = {"Authorization": f"Bearer {api_key}"}

    async def fetch_prices(self, tickers: list[str]) -> dict[str, float]:
        """One REST call for all tickers; raises on HTTP errors."""
        response = await self._client.get(
            SNAPSHOT_PATH,
            params={"tickers": ",".join(tickers)},
            headers=self._headers,
        )
        response.raise_for_status()
        return parse_snapshot(response.json())
