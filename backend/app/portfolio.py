"""Portfolio REST endpoints."""

import sqlite3
from contextlib import closing
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app import config
from db import connect
from portfolio.snapshots import get_history
from portfolio.trading import TradeError, execute_trade
from portfolio.valuation import get_portfolio

router = APIRouter(prefix="/api/portfolio")


class TradeRequest(BaseModel):
    """Market order: ticker, positive quantity (fractional ok), buy or sell."""

    ticker: str = Field(min_length=1)
    quantity: float = Field(gt=0)
    side: Literal["buy", "sell"]


def _conn() -> sqlite3.Connection:
    return connect(config.db_path())


@router.get("")
def read_portfolio(request: Request) -> dict:
    """Positions, cash balance, total value and unrealized P&L."""
    with closing(_conn()) as conn:
        return get_portfolio(conn, request.app.state.price_cache)


@router.post("/trade")
def trade(order: TradeRequest, request: Request) -> dict:
    """Execute a market order at the current price; 400 if it fails validation."""
    with closing(_conn()) as conn:
        try:
            return execute_trade(
                conn, request.app.state.price_cache, order.ticker, order.side, order.quantity
            )
        except TradeError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/history")
def history() -> list[dict]:
    """Portfolio value snapshots, oldest first, for the P&L chart."""
    with closing(_conn()) as conn:
        return get_history(conn)
