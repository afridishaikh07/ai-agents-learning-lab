"""Environment-backed settings shared by agent implementations."""

from functools import lru_cache

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
DEFAULT_GROQ_BASE_URL = "https://api.groq.com/openai/v1"


class Settings(BaseSettings):
    """Configuration loaded from the backend process environment."""

    model_config = SettingsConfigDict(extra="ignore")

    groq_api_key: SecretStr = Field(validation_alias="GROQ_API_KEY")
    groq_model: str = Field(
        default=DEFAULT_GROQ_MODEL,
        validation_alias="GROQ_MODEL",
    )
    groq_base_url: str = Field(
        default=DEFAULT_GROQ_BASE_URL,
        validation_alias="GROQ_BASE_URL",
    )

    @field_validator("groq_model")
    @classmethod
    def use_default_model_when_empty(cls, value: str) -> str:
        """Treat an empty example-env value as the documented model default."""
        return value.strip() or DEFAULT_GROQ_MODEL

    @field_validator("groq_base_url")
    @classmethod
    def use_default_base_url_when_empty(cls, value: str) -> str:
        """Treat an empty optional base URL as the Groq-compatible endpoint."""
        return value.strip() or DEFAULT_GROQ_BASE_URL


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings instance."""
    return Settings()
