"""LLM response parsing and mock tests."""

import pytest

from chat.mock import mock_response
from chat.parsing import FALLBACK_MESSAGE, parse_llm_response

FULL = (
    '{"message": "Buying.", "trades": [{"ticker": "AAPL", "side": "buy", "quantity": 10}],'
    ' "watchlist_changes": [{"ticker": "PYPL", "action": "add"}]}'
)


def test_parse_full_response():
    result = parse_llm_response(FULL)
    assert result.message == "Buying."
    assert (result.trades[0].ticker, result.trades[0].side, result.trades[0].quantity) == ("AAPL", "buy", 10)
    assert (result.watchlist_changes[0].ticker, result.watchlist_changes[0].action) == ("PYPL", "add")


def test_parse_message_only_defaults_to_no_actions():
    result = parse_llm_response('{"message": "Hello"}')
    assert result.trades == [] and result.watchlist_changes == []


def test_parse_accepts_code_fenced_json():
    assert parse_llm_response(f"```json\n{FULL}\n```").trades[0].ticker == "AAPL"


@pytest.mark.parametrize(
    "bad",
    [
        None,
        "",
        "not json at all",
        '{"trades": []}',
        '{"message": "x", "trades": [{"ticker": "AAPL", "side": "hold", "quantity": 1}]}',
        '{"message": "x", "trades": [{"ticker": "AAPL", "side": "buy", "quantity": "lots"}]}',
        '{"message": "x", "watchlist_changes": [{"ticker": "A", "action": "swap"}]}',
        '["message"]',
    ],
)
def test_malformed_response_falls_back_to_no_actions(bad):
    result = parse_llm_response(bad)
    assert result.message == FALLBACK_MESSAGE
    assert result.trades == [] and result.watchlist_changes == []


def test_mock_buy_and_sell():
    buy = parse_llm_response(mock_response("Please buy 5 aapl"))
    sell = parse_llm_response(mock_response("sell 2.5 MSFT now"))
    assert [(t.ticker, t.side, t.quantity) for t in buy.trades] == [("AAPL", "buy", 5.0)]
    assert [(t.ticker, t.side, t.quantity) for t in sell.trades] == [("MSFT", "sell", 2.5)]


def test_mock_watchlist_changes():
    add = parse_llm_response(mock_response("add PYPL to watchlist"))
    remove = parse_llm_response(mock_response("remove pypl from the watchlist"))
    assert [(c.ticker, c.action) for c in add.watchlist_changes] == [("PYPL", "add")]
    assert [(c.ticker, c.action) for c in remove.watchlist_changes] == [("PYPL", "remove")]


def test_mock_default_reply_has_no_actions_and_is_deterministic():
    first = mock_response("how is my portfolio?")
    assert first == mock_response("how is my portfolio?")
    result = parse_llm_response(first)
    assert result.trades == [] and result.watchlist_changes == []
