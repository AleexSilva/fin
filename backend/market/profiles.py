"""Seed prices, volatility and correlation groups for the simulator."""

SEED_PRICES = {
    "AAPL": 190.0, "GOOGL": 175.0, "MSFT": 420.0, "AMZN": 185.0,
    "TSLA": 250.0, "NVDA": 130.0, "META": 500.0, "JPM": 200.0,
    "V": 275.0, "NFLX": 650.0,
}  # fmt: skip

VOLATILITY = {"TSLA": 0.55, "NVDA": 0.45, "NFLX": 0.38, "META": 0.35, "JPM": 0.22, "V": 0.2}
DEFAULT_VOLATILITY = 0.28
DEFAULT_DRIFT = 0.08

GROUPS = {
    "tech": {"AAPL", "GOOGL", "MSFT", "AMZN", "NVDA", "META", "NFLX", "TSLA"},
    "finance": {"JPM", "V"},
}
GROUP_CORRELATION = 0.7


def group_of(ticker: str) -> str | None:
    """Correlation group of a ticker, or None for unknown tickers."""
    for name, members in GROUPS.items():
        if ticker in members:
            return name
    return None
