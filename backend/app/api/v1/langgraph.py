"""LangGraph chat endpoint."""

import logging
from uuid import uuid4

from ai_agents_lab_common.schemas.chat import ChatMetadata, ChatRequest, ChatResponse
from ai_agents_lab_langgraph.services.agent_service import (
    AgentConfigurationError as LangGraphConfigurationError,
)
from ai_agents_lab_langgraph.services.agent_service import (
    AgentInvocationError as LangGraphInvocationError,
)
from ai_agents_lab_langgraph.services.agent_service import LangGraphAgentService
from fastapi import APIRouter, HTTPException, Request

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/langgraph", tags=["langgraph"])


@router.post("/chat", response_model=ChatResponse)
def chat_with_supervisor(
    chat_request: ChatRequest,
    request: Request,
) -> ChatResponse:
    """Send a message to the thread-scoped LangGraph Supervisor."""
    thread_id = chat_request.thread_id or str(uuid4())
    service: LangGraphAgentService = request.app.state.langgraph_agent_service

    try:
        result = service.chat(chat_request.message, thread_id)
    except LangGraphConfigurationError as error:
        logger.exception("LangGraph agent configuration failed")
        raise HTTPException(
            status_code=503,
            detail="The LangGraph agent is not configured.",
        ) from error
    except LangGraphInvocationError as error:
        logger.exception("LangGraph agent request failed")
        raise HTTPException(
            status_code=502,
            detail="The LangGraph agent could not complete this request.",
        ) from error

    return ChatResponse(
        framework="langgraph",
        response=result.response,
        thread_id=thread_id,
        metadata=ChatMetadata(
            supervisor_agent=True,
            weather_agent_used=result.weather_agent_used,
            order_agent_used=result.order_agent_used,
        ),
    )
