"""Structured output schema the LLM must follow (spec section 9)."""

from typing import Literal

from pydantic import BaseModel, Field


class TradeAction(BaseModel):
    """A market order the assistant wants to place."""

    ticker: str
    side: Literal["buy", "sell"]
    quantity: float


class WatchlistChange(BaseModel):
    """A watchlist modification the assistant wants to make."""

    ticker: str
    action: Literal["add", "remove"]


class LLMResponse(BaseModel):
    """Assistant reply: message plus optional trades and watchlist changes."""

    message: str
    trades: list[TradeAction] = Field(default_factory=list)
    watchlist_changes: list[WatchlistChange] = Field(default_factory=list)
