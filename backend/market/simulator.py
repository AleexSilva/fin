"""Market simulator: correlated geometric Brownian motion with random events."""

import math
import random

from market.profiles import (
    DEFAULT_DRIFT,
    DEFAULT_VOLATILITY,
    GROUP_CORRELATION,
    SEED_PRICES,
    VOLATILITY,
    group_of,
)
from market.source import MarketDataSource

SECONDS_PER_TRADING_YEAR = 252 * 6.5 * 3600


def gbm_step(price: float, drift: float, vol: float, dt: float, shock: float) -> float:
    """One exact GBM step: S * exp((mu - sigma^2/2) dt + sigma sqrt(dt) Z)."""
    return price * math.exp((drift - 0.5 * vol**2) * dt + vol * math.sqrt(dt) * shock)


class Simulator(MarketDataSource):
    """Simulated prices; tickers in a group share a common random shock.

    `time_scale` speeds up market time so moves are visible at a 500ms tick.
    `event_prob` is the per ticker, per tick chance of a sudden 2-5% move.
    """

    def __init__(
        self,
        interval: float = 0.5,
        time_scale: float = 100.0,
        event_prob: float = 0.002,
        seed: int | None = None,
    ) -> None:
        self.interval = interval
        self.event_prob = event_prob
        self._dt = interval * time_scale / SECONDS_PER_TRADING_YEAR
        self._rng = random.Random(seed)
        self._prices: dict[str, float] = {}

    async def fetch_prices(self, tickers: list[str]) -> dict[str, float]:
        """Advance every ticker one step and return prices rounded to cents."""
        return self.step(tickers)

    def step(self, tickers: list[str]) -> dict[str, float]:
        """Advance the simulation one tick."""
        group_shocks = {g: self._rng.gauss(0, 1) for g in ("tech", "finance")}
        for ticker in tickers:
            self._prices[ticker] = self._next_price(ticker, group_shocks)
        return {t: round(self._prices[t], 2) for t in tickers}

    def _next_price(self, ticker: str, group_shocks: dict[str, float]) -> float:
        price = self._prices.get(ticker) or self._seed_price(ticker)
        shock = self._shock(ticker, group_shocks)
        vol = VOLATILITY.get(ticker, DEFAULT_VOLATILITY)
        price = gbm_step(price, DEFAULT_DRIFT, vol, self._dt, shock)
        if self._rng.random() < self.event_prob:
            price *= 1 + self._rng.choice((-1, 1)) * self._rng.uniform(0.02, 0.05)
        return price

    def _shock(self, ticker: str, group_shocks: dict[str, float]) -> float:
        own = self._rng.gauss(0, 1)
        group = group_of(ticker)
        if group is None:
            return own
        rho = GROUP_CORRELATION
        return rho * group_shocks[group] + math.sqrt(1 - rho**2) * own

    def _seed_price(self, ticker: str) -> float:
        return SEED_PRICES.get(ticker) or self._rng.uniform(50, 300)
