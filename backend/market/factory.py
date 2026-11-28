"""Select the market data source from configuration."""

from market.massive import MassiveSource
from market.simulator import Simulator
from market.source import MarketDataSource


def create_source(api_key: str | None, poll_interval: float) -> MarketDataSource:
    """Massive client if an API key is set, otherwise the simulator."""
    if api_key:
        return MassiveSource(api_key, interval=poll_interval)
    return Simulator()
