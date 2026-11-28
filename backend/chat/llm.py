"""LLM call: LiteLLM -> OpenRouter -> Cerebras with structured output."""

import litellm

from chat.schema import LLMResponse

MODEL = "openrouter/openai/gpt-oss-120b"
PROVIDER_ROUTING = {"provider": {"order": ["cerebras"]}}


async def call_llm(messages: list[dict]) -> str | None:
    """Request a structured reply and return the raw JSON text.

    Reads OPENROUTER_API_KEY from the environment (done by LiteLLM).
    """
    response = await litellm.acompletion(
        model=MODEL,
        messages=messages,
        response_format=LLMResponse,
        extra_body=PROVIDER_ROUTING,
    )
    return response.choices[0].message.content
