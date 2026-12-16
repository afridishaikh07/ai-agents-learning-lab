"""HTTP contracts for the Strands API."""

from typing import Literal

from ai_agents_lab_common.schemas.chat import ChatMetadata, ChatRequest, ChatResponse
from pydantic import BaseModel

from app.schemas.agents import AgentDescriptor


class StrandsChatRequest(ChatRequest):
    """Strands endpoint input using the shared chat contract."""


StrandsChatMetadata = ChatMetadata


class StrandsChatResponse(ChatResponse):
    """Successful Strands response using the shared chat contract."""

    framework: Literal["strands"] = "strands"


class StrandsAgentsResponse(BaseModel):
    """Available Strands agents."""

    framework: Literal["strands"] = "strands"
    agents: list[AgentDescriptor]


class HealthResponse(BaseModel):
    """Basic API process health."""

    status: Literal["ok"] = "ok"
