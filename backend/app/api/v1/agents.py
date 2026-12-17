"""Framework and agent discovery endpoint."""

from fastapi import APIRouter

from app.schemas.agents import (
    AgentDescriptor,
    FrameworkAgents,
    FrameworkDiscoveryResponse,
)

router = APIRouter(prefix="/api/v1", tags=["agents"])


@router.get("/agents", response_model=FrameworkDiscoveryResponse)
def list_available_frameworks() -> FrameworkDiscoveryResponse:
    """List frameworks and the agents available under each."""
    return FrameworkDiscoveryResponse(
        frameworks=[
            FrameworkAgents(
                framework="strands",
                agents=[
                    AgentDescriptor(
                        id="supervisor_agent",
                        role="supervisor",
                        description=(
                            "Answers general questions and delegates current-weather "
                            "requests to a specialist Weather Agent."
                        ),
                    ),
                    AgentDescriptor(
                        id="weather_agent",
                        role="specialist",
                        description="Retrieves and summarizes current city weather.",
                    ),
                    AgentDescriptor(
                        id="order_agent",
                        role="specialist",
                        description="Manages customer orders and updates their status.",
                    ),
                ],
            ),
            FrameworkAgents(
                framework="langgraph",
                agents=[
                    AgentDescriptor(
                        id="supervisor",
                        role="supervisor",
                        description=(
                            "Routes general questions and weather requests through "
                            "an explicit LangGraph workflow."
                        ),
                    ),
                    AgentDescriptor(
                        id="weather_agent",
                        role="specialist",
                        description="Retrieves current weather using the shared Open-Meteo client.",
                    ),
                ],
            ),
        ]
    )
