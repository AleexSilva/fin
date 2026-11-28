"""Chat message storage and recent history for LLM context."""

import json
import sqlite3
import uuid
from datetime import UTC, datetime

from db.seed import DEFAULT_USER

HISTORY_LIMIT = 20


def load_history(conn: sqlite3.Connection, limit: int = HISTORY_LIMIT) -> list[dict]:
    """Most recent messages, oldest first, as LLM chat messages.

    Executed actions are appended to assistant messages so the model sees
    what actually happened, including failures.
    """
    rows = conn.execute(
        "SELECT role, content, actions FROM chat_messages WHERE user_id = ?"
        " ORDER BY created_at DESC, rowid DESC LIMIT ?",
        (DEFAULT_USER, limit),
    ).fetchall()
    return [_as_llm_message(r) for r in reversed(rows)]


def _as_llm_message(row: sqlite3.Row) -> dict:
    content = row["content"]
    if row["actions"]:
        content += f"\n[Actions taken: {row['actions']}]"
    return {"role": row["role"], "content": content}


def save_exchange(conn: sqlite3.Connection, user_message: str, reply: str, actions: dict) -> None:
    """Store the user message and the assistant reply with its actions JSON."""
    rows = [
        ("user", user_message, None),
        ("assistant", reply, json.dumps(actions)),
    ]
    with conn:
        for role, content, action_json in rows:
            conn.execute(
                "INSERT INTO chat_messages (id, user_id, role, content, actions, created_at)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (str(uuid.uuid4()), DEFAULT_USER, role, content, action_json, datetime.now(UTC).isoformat()),
            )
