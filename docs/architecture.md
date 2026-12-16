# Architecture

## Deployment boundaries

The frontend and backend are independent applications. Next.js can be deployed
to Vercel, while FastAPI runs on a Python-compatible host. The browser knows
only the backend base URL; Groq credentials and model configuration remain on
the backend.

```mermaid
flowchart LR
    Browser[Browser] -->|NEXT_PUBLIC_API_BASE_URL| Next[Next.js frontend]
    Next -->|HTTP /api/v1| API[FastAPI gateway]
    API --> Common[common: schemas, settings, logging]
    API --> LG[LangGraph implementation]
    API --> ST[Strands implementation]
    LG --> Groq[Groq API]
    ST --> Groq
```

## Responsibilities

- `frontend/` owns presentation, chat history shown in the UI, framework
  selection, and HTTP calls. It does not contain model credentials.
- `backend/app/` will own HTTP routing, request validation, CORS, and conversion
  of framework results into the shared response schema.
- `common/` will hold cross-framework configuration, schemas, logging, and
  shared utilities. Framework-specific state and execution details do not go
  here.
- `langgraph/` and `strands/` are separate Python distributions and own their
  respective agent behavior, prompts, tools, and framework-specific services.

The Python import packages have prefixed names (`ai_agents_lab_langgraph` and
`ai_agents_lab_strands`). The project folders can still be named after the
frameworks without shadowing the installed `langgraph` SDK.

## Planned request flow

1. The user selects a framework and submits a message from the shared UI.
2. The frontend posts the message and a conversation `thread_id` to that
   framework's chat endpoint.
3. FastAPI validates the common request model and dispatches to the selected
   implementation.
4. The framework-specific agent invokes the configured Groq model and, when
   available, its registered tools.
5. The gateway returns the common response shape, including framework,
   response, thread identifier, and metadata.

The LangGraph agent will make state and graph transitions explicit and use a
checkpoint mechanism for thread-scoped conversation continuity. The Strands
agent will use its own agent execution and model/tool registration APIs. The
shared API contract keeps the frontend consistent without forcing the agent
internals to look alike.

This document describes the target architecture. The endpoints and agents are
added in later phases.
