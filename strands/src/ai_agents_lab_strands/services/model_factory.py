"""Shared model configuration for Strands agents."""

import os

from strands.models.openai import OpenAIModel

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_GROQ_MODEL_ID = "openai/gpt-oss-120b"


def create_groq_model() -> OpenAIModel:
    """Create an OpenAI-compatible model client configured for Groq."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY must be set to create a Groq model.")

    return OpenAIModel(
        client_args={
            "api_key": api_key,
            "base_url": GROQ_BASE_URL,
        },
        model_id=os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL_ID),
        params={
            "temperature": 1,
            "max_tokens": 2048,
        },
    )
