"""Framework and agent discovery endpoint."""

from ai_agents_lab_common.services.order_service import get_all_orders
from fastapi import APIRouter

from app.schemas.agents import (
    AgentDescriptor,
    FrameworkAgents,
    FrameworkDiscoveryResponse,
)

router = APIRouter(prefix="/api/v1", tags=["agents"])


@router.get("/orders")
def list_orders() -> dict[str, object]:
    """Return the order data used by the Order Agents."""
    return {"orders": get_all_orders()}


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
                    AgentDescriptor(
                        id="order_agent",
                        role="specialist",
                        description="Manages customer orders and updates their status.",
                    ),
                ],
            ),
        ]
    )
