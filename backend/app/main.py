"""FastAPI application: API routes plus static frontend serving."""

import asyncio
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import chat_routes, config, stream, watchlist_routes
from app import portfolio as portfolio_routes
from db import init_db
from market.cache import PriceCache
from market.factory import create_source
from market.feed import run_feed
from market.tickers import watched_tickers
from portfolio.snapshots import run_snapshots


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create and seed the database, then run the price feed and snapshot tasks."""
    db_path = config.db_path()
    init_db(db_path)
    app.state.price_cache = PriceCache()
    source = create_source(config.massive_api_key(), config.massive_poll_interval())
    feed = asyncio.create_task(
        run_feed(source, app.state.price_cache, lambda: watched_tickers(db_path))
    )
    snapshots = asyncio.create_task(run_snapshots(db_path, app.state.price_cache))
    yield
    for task in (feed, snapshots):
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


def create_app() -> FastAPI:
    """Build the app; the frontend is mounted last so /api routes win."""
    app = FastAPI(title="FinAlly", lifespan=lifespan)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        """Health check for Docker and deployment."""
        return {"status": "ok"}

    app.include_router(stream.router)
    app.include_router(portfolio_routes.router)
    app.include_router(chat_routes.router)
    app.include_router(watchlist_routes.router)

    static = config.static_dir()
    if static.is_dir():
        app.mount("/", StaticFiles(directory=static, html=True), name="static")
    return app


app = create_app()
