"""Shared request and response schemas for framework chat APIs."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

FrameworkName = Literal["strands", "langgraph"]


class ChatRequest(BaseModel):
    """A user message and optional conversation identifier."""

    message: str = Field(min_length=1, max_length=10_000)
    thread_id: str | None = Field(default=None, min_length=1, max_length=128)

    @field_validator("message")
    @classmethod
    def normalize_message(cls, message: str) -> str:
        normalized_message = message.strip()
        if not normalized_message:
            raise ValueError("message must contain non-whitespace characters")
        return normalized_message

    @field_validator("thread_id")
    @classmethod
    def normalize_thread_id(cls, thread_id: str | None) -> str | None:
        if thread_id is None:
            return None
        normalized_thread_id = thread_id.strip()
        if not normalized_thread_id:
            raise ValueError("thread_id must contain non-whitespace characters")
        return normalized_thread_id


class ChatMetadata(BaseModel):
    """Execution metadata common to framework chat responses."""

    supervisor_agent: bool
    weather_agent_used: bool
    order_agent_used: bool = False


class ChatResponse(BaseModel):
    """Successful response shared by Strands and LangGraph."""

    framework: FrameworkName
    response: str
    thread_id: str
    metadata: ChatMetadata
