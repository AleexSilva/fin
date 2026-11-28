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
