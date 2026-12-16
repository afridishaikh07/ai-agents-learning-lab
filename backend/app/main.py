"""FastAPI application for AI Agents Learning Lab."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from ai_agents_lab_strands.services.agent_service import StrandsAgentService
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.strands import router as strands_router
from app.schemas.strands import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Create one API-lifetime service; agents are created lazily per thread."""
    service = StrandsAgentService()
    app.state.strands_agent_service = service
    try:
        yield
    finally:
        service.close()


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


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Report that the API process is responsive."""
    return HealthResponse()
