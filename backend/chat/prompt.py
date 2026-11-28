"""System prompt and message assembly for the LLM."""

import json

SYSTEM_PROMPT = """You are FinAlly, an AI trading assistant inside a simulated trading workstation.
- Analyze portfolio composition, risk concentration and P&L.
- Suggest trades with reasoning.
- Execute trades when the user asks or agrees, using the trades field.
- Manage the watchlist proactively using watchlist_changes.
- Be concise and data-driven.
Trades are market orders filled at the current price; the money is simulated.
Always respond with valid JSON matching the schema: message (required),
trades (list of {ticker, side buy|sell, quantity}), watchlist_changes
(list of {ticker, action add|remove}). Use empty lists when there is nothing to do."""


def build_messages(
    portfolio: dict, watchlist: list[dict], history: list[dict], user_message: str
) -> list[dict]:
    """System prompt with live portfolio context, recent history, then the new message."""
    context = {"portfolio": portfolio, "watchlist": watchlist}
    system = f"{SYSTEM_PROMPT}\n\nCurrent state:\n{json.dumps(context)}"
    return [
        {"role": "system", "content": system},
        *history,
        {"role": "user", "content": user_message},
    ]
