"""Chat endpoint."""

import logging

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app import config
from chat.service import LLMError, handle_chat

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/chat")


class ChatRequest(BaseModel):
    """A user chat message."""

    message: str = Field(min_length=1)


@router.post("")
async def chat(body: ChatRequest, request: Request) -> dict:
    """Send a message; returns the reply with executed trades and watchlist changes.

    502 if the LLM provider call fails.
    """
    try:
        return await handle_chat(config.db_path(), request.app.state.price_cache, body.message)
    except LLMError as exc:
        log.warning("LLM request failed: %s", exc)
        raise HTTPException(502, f"LLM request failed: {exc}") from exc
