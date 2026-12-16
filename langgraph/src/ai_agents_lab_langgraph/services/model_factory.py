"""LangChain model construction using shared Groq settings."""

from ai_agents_lab_common.config.settings import get_settings
from langchain_groq import ChatGroq


def create_groq_chat_model() -> ChatGroq:
    """Create the Groq-backed LangChain chat model."""
    settings = get_settings()
    return ChatGroq(
        model=settings.groq_model,
        temperature=1,
        max_tokens=2048,
        api_key=settings.groq_api_key.get_secret_value(),
        base_url=_groq_sdk_base_url(settings.groq_base_url),
    )


def _groq_sdk_base_url(base_url: str) -> str:
    """Remove the OpenAI API path that the Groq SDK appends to requests."""
    return base_url.rstrip("/").removesuffix("/openai/v1")
