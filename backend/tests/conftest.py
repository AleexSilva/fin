"""Shared fixtures: isolated database and static directories per test."""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def paths(tmp_path, monkeypatch):
    """Point DB_PATH and STATIC_DIR at a temp dir; static dir has an index."""
    static = tmp_path / "static"
    static.mkdir()
    (static / "index.html").write_text("<h1>FinAlly</h1>")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "db" / "finally.db"))
    monkeypatch.setenv("STATIC_DIR", str(static))
    return tmp_path


@pytest.fixture
def client(paths):
    """TestClient that runs the app lifespan (database init)."""
    with TestClient(create_app()) as c:
        yield c
