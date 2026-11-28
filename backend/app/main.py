"""FastAPI application: API routes plus static frontend serving."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import config
from db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create and seed the database on startup if needed."""
    init_db(config.db_path())
    yield


def create_app() -> FastAPI:
    """Build the app; the frontend is mounted last so /api routes win."""
    app = FastAPI(title="FinAlly", lifespan=lifespan)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        """Health check for Docker and deployment."""
        return {"status": "ok"}

    static = config.static_dir()
    if static.is_dir():
        app.mount("/", StaticFiles(directory=static, html=True), name="static")
    return app


app = create_app()
