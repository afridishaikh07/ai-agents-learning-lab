"""HTTP contracts for the Strands API."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class StrandsChatRequest(BaseModel):
    """User message and optional conversation identifier."""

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


class StrandsChatMetadata(BaseModel):
    """Execution details for one successful Supervisor turn."""

    supervisor_agent: bool
    weather_agent_used: bool


class StrandsChatResponse(BaseModel):
    """Successful Strands chat response."""

    framework: Literal["strands"] = "strands"
    response: str
    thread_id: str
    metadata: StrandsChatMetadata


class AgentDescriptor(BaseModel):
    """Public description of an agent in this framework."""

    id: str
    role: str
    description: str


class StrandsAgentsResponse(BaseModel):
    """Available Strands agents."""

    framework: Literal["strands"] = "strands"
    agents: list[AgentDescriptor]


class HealthResponse(BaseModel):
    """Basic API process health."""

    status: Literal["ok"] = "ok"
