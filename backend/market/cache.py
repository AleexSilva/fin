"""Shared in-memory price cache written by the feed, read by SSE streams."""

import time
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class PriceUpdate:
    """Latest price for a ticker with the previous price and direction."""

    ticker: str
    price: float
    previous_price: float
    timestamp: float
    direction: str  # "up", "down" or "flat"

    def to_dict(self) -> dict:
        """Plain dict for JSON serialization."""
        return asdict(self)


def direction_of(price: float, previous: float) -> str:
    """Classify a price move as up, down or flat."""
    if price > previous:
        return "up"
    if price < previous:
        return "down"
    return "flat"


class PriceCache:
    """Latest, previous price and timestamp per ticker."""

    def __init__(self) -> None:
        self._prices: dict[str, PriceUpdate] = {}

    def update(self, ticker: str, price: float, timestamp: float | None = None) -> PriceUpdate:
        """Store a new price; the first price for a ticker has no prior move."""
        old = self._prices.get(ticker)
        previous = old.price if old else price
        update = PriceUpdate(
            ticker=ticker,
            price=price,
            previous_price=previous,
            timestamp=timestamp if timestamp is not None else time.time(),
            direction=direction_of(price, previous),
        )
        self._prices[ticker] = update
        return update

    def get(self, ticker: str) -> PriceUpdate | None:
        """Latest update for a ticker, or None if never priced."""
        return self._prices.get(ticker)

    def snapshot(self) -> list[PriceUpdate]:
        """All latest updates, sorted by ticker."""
        return [self._prices[t] for t in sorted(self._prices)]
