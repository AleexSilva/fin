"""Deterministic mock LLM for tests and development without an API key."""

import re

from chat.schema import LLMResponse, TradeAction, WatchlistChange

TRADE = re.compile(r"\b(buy|sell)\s+(\d+(?:\.\d+)?)\s+([A-Za-z][A-Za-z0-9.]*)", re.I)
WATCH = re.compile(r"\b(add|remove)\s+([A-Za-z][A-Za-z0-9.]*)\s+(?:to|from)\s+(?:the\s+)?watchlist", re.I)


def mock_response(user_message: str) -> str:
    """Return JSON text for a canned reply.

    Understands "buy 5 AAPL", "sell 2 MSFT", "add PYPL to watchlist" and
    "remove PYPL from watchlist"; anything else gets a fixed greeting.
    """
    trades = [
        TradeAction(ticker=t.upper(), side=side.lower(), quantity=float(qty))
        for side, qty, t in TRADE.findall(user_message)
    ]
    changes = [
        WatchlistChange(ticker=t.upper(), action=action.lower())
        for action, t in WATCH.findall(user_message)
    ]
    if trades or changes:
        message = "Mock assistant: executing your request."
    else:
        message = "Mock assistant: I can analyze your portfolio, trade and manage your watchlist."
    return LLMResponse(message=message, trades=trades, watchlist_changes=changes).model_dump_json()
