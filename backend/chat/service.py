"""Chat flow: build context, call the LLM, auto-execute, store, respond."""

from contextlib import closing
from pathlib import Path

from app import config, watchlist
from chat.actions import apply_trades, apply_watchlist_changes
from chat.history import load_history, save_exchange
from chat.llm import call_llm
from chat.mock import mock_response
from chat.parsing import parse_llm_response
from chat.prompt import build_messages
from db import connect
from market.cache import PriceCache
from portfolio.valuation import get_portfolio


class LLMError(RuntimeError):
    """The LLM provider call failed (network, auth, rate limit, ...)."""


async def get_raw_reply(messages: list[dict], user_message: str) -> str | None:
    """Mock reply when LLM_MOCK=true, otherwise the real LLM call."""
    if config.llm_mock():
        return mock_response(user_message)
    try:
        return await call_llm(messages)
    except Exception as exc:
        raise LLMError(type(exc).__name__) from exc


async def handle_chat(db_path: Path, cache: PriceCache, user_message: str) -> dict:
    """Run one chat turn and return {message, trades, watchlist_changes}.

    Watchlist changes run before trades. Per-action failures (for example
    insufficient cash) are returned in the action results, not raised.
    """
    with closing(connect(db_path)) as conn:
        portfolio = get_portfolio(conn, cache)
        messages = build_messages(
            portfolio,
            watchlist.list_watchlist(db_path, cache),
            load_history(conn),
            user_message,
        )
        reply = parse_llm_response(await get_raw_reply(messages, user_message))
        result = {
            "message": reply.message,
            "watchlist_changes": apply_watchlist_changes(db_path, reply.watchlist_changes),
            "trades": apply_trades(conn, cache, reply.trades),
        }
        save_exchange(conn, user_message, reply.message, {k: result[k] for k in ("trades", "watchlist_changes")})
    return result
