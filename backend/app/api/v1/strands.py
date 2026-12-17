"""Strands chat and agent discovery routes."""

import logging
from uuid import uuid4

from ai_agents_lab_strands.services.agent_service import (
    AgentConfigurationError,
    AgentInvocationError,
    StrandsAgentService,
)
from fastapi import APIRouter, HTTPException, Request

from app.schemas.strands import (
    AgentDescriptor,
    StrandsAgentsResponse,
    StrandsChatMetadata,
    StrandsChatRequest,
    StrandsChatResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/strands", tags=["strands"])


@router.post("/chat", response_model=StrandsChatResponse)
def chat_with_supervisor(
    chat_request: StrandsChatRequest,
    request: Request,
) -> StrandsChatResponse:
    """Send a message to the thread-scoped Supervisor Agent."""
    thread_id = chat_request.thread_id or str(uuid4())
    service: StrandsAgentService = request.app.state.strands_agent_service

    try:
        result = service.chat(chat_request.message, thread_id)
    except AgentConfigurationError as error:
        logger.exception("Strands agent configuration failed")
        raise HTTPException(
            status_code=503,
            detail="The Strands agent is not configured.",
        ) from error
    except AgentInvocationError as error:
        logger.exception("Strands agent request failed")
        raise HTTPException(
            status_code=502,
            detail="The Strands agent could not complete this request.",
        ) from error

    return StrandsChatResponse(
        response=result.response,
        thread_id=thread_id,
        metadata=StrandsChatMetadata(
            supervisor_agent=True,
            weather_agent_used=result.weather_agent_used,
            order_agent_used=result.order_agent_used,
        ),
    )


@router.get("/agents", response_model=StrandsAgentsResponse)
def list_strands_agents() -> StrandsAgentsResponse:
    """Describe the agents available through this Strands integration."""
    return StrandsAgentsResponse(
        agents=[
            AgentDescriptor(
                id="supervisor_agent",
                role="supervisor",
                description=(
                    "Answers general questions, delegates current-weather and order-management"
                    "requests to the Weather Agent and Order Agent."
                ),
            ),
            AgentDescriptor(
                id="weather_agent",
                role="specialist",
                description="Retrieves and summarizes current weather for a named city.",
            ),
            AgentDescriptor(
                id="order_agent",
                role="specialist",
                description="Manages customer orders and updates their status.",
            ),
        ]
    )
