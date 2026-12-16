"""FastAPI application for AI Agents Learning Lab."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from ai_agents_lab_langgraph.services.agent_service import LangGraphAgentService
from ai_agents_lab_strands.services.agent_service import StrandsAgentService
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.agents import router as agents_router
from app.api.v1.langgraph import router as langgraph_router
from app.api.v1.strands import router as strands_router
from app.schemas.strands import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Create one API-lifetime service; agents are created lazily per thread."""
    strands_service = StrandsAgentService()
    langgraph_service = LangGraphAgentService()
    app.state.strands_agent_service = strands_service
    app.state.langgraph_agent_service = langgraph_service
    try:
        yield
    finally:
        langgraph_service.close()
        strands_service.close()


app = FastAPI(
    title="AI Agents Learning Lab API",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(strands_router)
app.include_router(langgraph_router)
app.include_router(agents_router)


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Report that the API process is responsive."""
    return HealthResponse()
