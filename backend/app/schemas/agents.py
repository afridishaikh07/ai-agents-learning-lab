"""Agent and framework discovery response models."""

from typing import Literal

from pydantic import BaseModel

FrameworkId = Literal["strands", "langgraph"]


class AgentDescriptor(BaseModel):
    """Public description of one framework agent."""

    id: str
    role: str
    description: str


class FrameworkAgents(BaseModel):
    """Framework identifier and the agents it exposes."""

    framework: FrameworkId
    agents: list[AgentDescriptor]


class FrameworkDiscoveryResponse(BaseModel):
    """Frameworks currently available through the API."""

    frameworks: list[FrameworkAgents]
