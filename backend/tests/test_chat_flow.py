"""Chat endpoint tests: mock mode, trade validation, history, failures."""

import json

import pytest

from app import config
from db import connect


@pytest.fixture
def mock_client(client, monkeypatch):
    """Client in LLM_MOCK mode with AAPL priced at 100."""
    monkeypatch.setenv("LLM_MOCK", "true")
    client.app.state.price_cache.update("AAPL", 100.0)
    return client


def say(client, message):
    return client.post("/api/chat", json={"message": message})


def stored_messages():
    conn = connect(config.db_path())
    rows = conn.execute("SELECT role, content, actions FROM chat_messages ORDER BY rowid").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def test_mock_is_off_by_default(monkeypatch):
    monkeypatch.delenv("LLM_MOCK", raising=False)
    assert config.llm_mock() is False


def test_mock_plain_message_returns_deterministic_reply(mock_client):
    first = say(mock_client, "hello").json()
    assert say(mock_client, "hello").json() == first
    assert first["trades"] == [] and first["watchlist_changes"] == []
    assert "Mock assistant" in first["message"]


def test_exchange_is_stored_with_actions_json(mock_client):
    say(mock_client, "buy 5 AAPL")
    user, assistant = stored_messages()
    assert (user["role"], user["content"], user["actions"]) == ("user", "buy 5 AAPL", None)
    assert assistant["role"] == "assistant"
    assert json.loads(assistant["actions"])["trades"][0]["ticker"] == "AAPL"


def test_chat_buy_executes_trade(mock_client):
    data = say(mock_client, "buy 5 AAPL").json()
    assert data["trades"] == [
        {"ticker": "AAPL", "side": "buy", "quantity": 5.0, "ok": True, "price": 100.0, "error": None}
    ]
    portfolio = mock_client.get("/api/portfolio").json()
    assert portfolio["cash_balance"] == 9500.0
    assert portfolio["positions"][0]["quantity"] == 5.0


def test_chat_sell_executes_trade(mock_client):
    say(mock_client, "buy 5 AAPL")
    data = say(mock_client, "sell 2 AAPL").json()
    assert data["trades"][0]["ok"] is True
    assert mock_client.get("/api/portfolio").json()["cash_balance"] == 9700.0


def test_chat_insufficient_cash_error_in_response_and_no_trade(mock_client):
    response = say(mock_client, "buy 1000 AAPL")
    assert response.status_code == 200
    trade = response.json()["trades"][0]
    assert trade["ok"] is False and "Insufficient cash" in trade["error"]
    portfolio = mock_client.get("/api/portfolio").json()
    assert portfolio["positions"] == [] and portfolio["cash_balance"] == 10000.0


def test_chat_oversell_error_in_response(mock_client):
    trade = say(mock_client, "sell 3 AAPL").json()["trades"][0]
    assert trade["ok"] is False and "Insufficient shares" in trade["error"]


def test_chat_unpriced_ticker_error(mock_client):
    trade = say(mock_client, "buy 1 ZZZZ").json()["trades"][0]
    assert trade["ok"] is False and "No price available" in trade["error"]


def test_chat_adds_and_removes_watchlist_ticker(mock_client):
    added = say(mock_client, "add PYPL to watchlist").json()["watchlist_changes"][0]
    assert added == {"ticker": "PYPL", "action": "add", "ok": True, "error": None}
    assert "PYPL" in [w["ticker"] for w in mock_client.get("/api/watchlist").json()]
    removed = say(mock_client, "remove PYPL from watchlist").json()["watchlist_changes"][0]
    assert removed["ok"] is True
    assert "PYPL" not in [w["ticker"] for w in mock_client.get("/api/watchlist").json()]


def test_chat_watchlist_duplicate_and_missing_report_errors(mock_client):
    dup = say(mock_client, "add AAPL to watchlist").json()["watchlist_changes"][0]
    missing = say(mock_client, "remove ZZZZ from watchlist").json()["watchlist_changes"][0]
    assert dup["ok"] is False and "already" in dup["error"]
    assert missing["ok"] is False and "not on the watchlist" in missing["error"]


def test_empty_message_rejected(mock_client):
    assert say(mock_client, "").status_code == 422


@pytest.fixture
def fake_llm(client, monkeypatch):
    """Real (non-mock) path with call_llm replaced; records the messages sent."""
    monkeypatch.setenv("LLM_MOCK", "false")
    client.app.state.price_cache.update("AAPL", 100.0)
    calls = {"messages": [], "reply": '{"message": "ok"}'}

    async def fake(messages):
        calls["messages"].append(messages)
        reply = calls["reply"]
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr("chat.service.call_llm", fake)
    return calls


def test_llm_reply_actions_are_executed(client, fake_llm):
    fake_llm["reply"] = json.dumps(
        {
            "message": "Buying AAPL and watching PYPL.",
            "trades": [{"ticker": "AAPL", "side": "buy", "quantity": 2}],
            "watchlist_changes": [{"ticker": "PYPL", "action": "add"}],
        }
    )
    data = say(client, "do it").json()
    assert data["message"] == "Buying AAPL and watching PYPL."
    assert data["trades"][0]["ok"] and data["watchlist_changes"][0]["ok"]
    assert client.get("/api/portfolio").json()["cash_balance"] == 9800.0


def test_llm_receives_portfolio_context_and_history(client, fake_llm):
    fake_llm["reply"] = '{"message": "bought", "trades": [{"ticker": "AAPL", "side": "buy", "quantity": 1}]}'
    say(client, "first")
    fake_llm["reply"] = '{"message": "second reply"}'
    say(client, "second")
    first, second = fake_llm["messages"]
    assert first[0]["role"] == "system" and "FinAlly" in first[0]["content"]
    assert "cash_balance" in first[0]["content"] and "AAPL" in first[0]["content"]
    assert first[-1] == {"role": "user", "content": "first"}
    roles = [m["role"] for m in second]
    assert roles == ["system", "user", "assistant", "user"]
    assert "Actions taken" in second[2]["content"]
    assert second[-1]["content"] == "second"


def test_malformed_llm_reply_is_graceful(client, fake_llm):
    fake_llm["reply"] = "I think you should buy stocks!"
    response = say(client, "advice?")
    assert response.status_code == 200
    data = response.json()
    assert "could not process" in data["message"]
    assert data["trades"] == [] and data["watchlist_changes"] == []


def test_llm_provider_failure_returns_502_and_stores_nothing(client, fake_llm):
    fake_llm["reply"] = TimeoutError("boom")
    response = say(client, "hi")
    assert response.status_code == 502
    assert "TimeoutError" in response.json()["detail"]
    assert stored_messages() == []
