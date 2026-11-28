"""Parse raw LLM text into a validated LLMResponse."""

import logging

from pydantic import ValidationError

from chat.schema import LLMResponse

log = logging.getLogger(__name__)

FALLBACK_MESSAGE = "Sorry, I could not process that response. Please try again."


def strip_code_fence(text: str) -> str:
    """Remove a surrounding ```json fence some models add."""
    text = text.strip()
    if text.startswith("```"):
        text = text.removeprefix("```json").removeprefix("```")
        text = text.removesuffix("```")
    return text.strip()


def parse_llm_response(text: str | None) -> LLMResponse:
    """Validate the model output; malformed output yields a safe no-action reply."""
    try:
        return LLMResponse.model_validate_json(strip_code_fence(text or ""))
    except ValidationError as exc:
        log.warning("Malformed LLM response: %s", exc.errors(include_input=False))
        return LLMResponse(message=FALLBACK_MESSAGE)
