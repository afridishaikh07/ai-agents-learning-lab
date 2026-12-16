"""Shared model configuration for Strands agents."""

from ai_agents_lab_common.config.settings import get_settings
from strands.models.openai import OpenAIModel


def create_groq_model() -> OpenAIModel:
    """Create an OpenAI-compatible model client configured for Groq."""
    settings = get_settings()

    return OpenAIModel(
        client_args={
            "api_key": settings.groq_api_key.get_secret_value(),
            "base_url": settings.groq_base_url,
        },
        model_id=settings.groq_model,
        params={
            "temperature": 1,
            "max_tokens": 2048,
        },
    )
