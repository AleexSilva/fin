"""Runtime paths, overridable through environment variables."""

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent


def db_path() -> Path:
    """SQLite file location: DB_PATH, default <project root>/db/finally.db."""
    default = BACKEND_DIR.parent / "db" / "finally.db"
    return Path(os.environ.get("DB_PATH", default))


def static_dir() -> Path:
    """Frontend export location: STATIC_DIR, default backend/static."""
    return Path(os.environ.get("STATIC_DIR", BACKEND_DIR / "static"))


def massive_api_key() -> str | None:
    """MASSIVE_API_KEY, or None when unset or empty (use the simulator)."""
    return os.environ.get("MASSIVE_API_KEY", "").strip() or None


def massive_poll_interval() -> float:
    """Seconds between Massive polls: MASSIVE_POLL_INTERVAL, default 15 (free tier)."""
    return float(os.environ.get("MASSIVE_POLL_INTERVAL", "15"))


def llm_mock() -> bool:
    """True when LLM_MOCK=true: use deterministic mock replies, no API call."""
    return os.environ.get("LLM_MOCK", "").strip().lower() == "true"
