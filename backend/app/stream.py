"""SSE endpoint streaming live prices from the shared cache."""

import asyncio
from collections.abc import AsyncIterable

from fastapi import APIRouter, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent

router = APIRouter()

PUSH_INTERVAL = 0.5


@router.get("/api/stream/prices", response_class=EventSourceResponse)
async def stream_prices(request: Request) -> AsyncIterable[ServerSentEvent]:
    """Push each ticker's latest price whenever it changes, checked every ~500ms.

    A new connection first receives every cached ticker. Events use the
    default SSE event type so EventSource.onmessage receives them.
    """
    cache = request.app.state.price_cache
    last_sent: dict[str, float] = {}
    while True:
        for update in cache.snapshot():
            if last_sent.get(update.ticker) != update.timestamp:
                last_sent[update.ticker] = update.timestamp
                yield ServerSentEvent(data=update.to_dict())
        await asyncio.sleep(PUSH_INTERVAL)
