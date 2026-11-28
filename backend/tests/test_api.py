"""API route and static serving tests."""

from fastapi.testclient import TestClient

from app import config
from app.main import create_app


def test_health_returns_ok(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_startup_creates_database_file(client):
    assert config.db_path().is_file()


def test_static_index_served_at_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "FinAlly" in response.text


def test_api_routes_take_precedence_over_static(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_missing_static_dir_still_serves_api(paths, monkeypatch):
    monkeypatch.setenv("STATIC_DIR", str(paths / "absent"))
    with TestClient(create_app()) as c:
        assert c.get("/api/health").status_code == 200
        assert c.get("/").status_code == 404
