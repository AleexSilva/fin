"""REST endpoints for the watchlist."""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, field_validator

from app import config, watchlist

router = APIRouter(prefix="/api/watchlist")


class AddTicker(BaseModel):
    """Request body for adding a ticker."""

    ticker: str

    @field_validator("ticker")
    @classmethod
    def _normalize(cls, value: str) -> str:
        return watchlist.normalize_ticker(value)


@router.get("")
def get_watchlist(request: Request) -> list[dict]:
    """Watchlist tickers with their latest prices (null until first priced)."""
    return watchlist.list_watchlist(config.db_path(), request.app.state.price_cache)


@router.post("", status_code=201)
def add_to_watchlist(body: AddTicker) -> dict[str, str]:
    """Add a ticker; 409 if it is already on the watchlist."""
    if not watchlist.add_ticker(config.db_path(), body.ticker):
        raise HTTPException(409, f"{body.ticker} is already on the watchlist")
    return {"ticker": body.ticker}


@router.delete("/{ticker}")
def remove_from_watchlist(ticker: str) -> dict[str, str]:
    """Remove a ticker; 404 if it is not on the watchlist."""
    ticker = ticker.strip().upper()
    if not watchlist.remove_ticker(config.db_path(), ticker):
        raise HTTPException(404, f"{ticker} is not on the watchlist")
    return {"ticker": ticker}
