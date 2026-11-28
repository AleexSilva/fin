"""SQLite schema, lazy initialization and seed data."""

from db.connection import connect, init_db

__all__ = ["connect", "init_db"]
