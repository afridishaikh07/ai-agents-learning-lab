# AI Agents Learning Lab

An educational monorepo for comparing conversational agents built with LangGraph
and Strands Agents SDK. The frontend and FastAPI backend are separate deployable
applications; both agent implementations use a shared Python contract and Groq
as the model provider.

## Repository map

```text
frontend/                         Next.js App Router application
backend/app/                      FastAPI API gateway
common/src/ai_agents_lab_common/   Shared Python configuration and contracts
langgraph/src/ai_agents_lab_langgraph/
                                  LangGraph-specific implementation
strands/src/ai_agents_lab_strands/
                                  Strands-specific implementation
docs/                             Architecture and learning notes
```

The Python implementation packages use prefixed import names. In particular,
the LangGraph project directory is not itself imported as `langgraph`; that name
belongs to the LangGraph SDK. This avoids shadowing the installed framework.

## Prerequisites

- Node.js 20 or newer and npm
- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/) for the Python workspace

## Local setup

Install the JavaScript workspace dependencies:

```bash
cd frontend
npm install
```

Install all Python workspace packages and development tools from the repository
root:

```bash
uv sync --all-packages
```

Copy the relevant example environment file before configuring a service:

```bash
cp frontend/.env.example frontend/.env.local
cp backend/.env.example backend/.env
```

Never put `GROQ_API_KEY` in a `NEXT_PUBLIC_*` variable or commit a real `.env`
file. The backend API is added in Phase 2; until then the frontend is only a
project scaffold.

## Learning roadmap

1. Repository structure and project setup
2. FastAPI application and health endpoint
3. Basic LangGraph conversational agent
4. Basic Strands conversational agent
5. Frontend dashboard and framework switching
6. Connect the frontend to both backend implementations
7. Error handling, testing, and educational documentation
8. Deployment preparation

See [docs/architecture.md](docs/architecture.md) for the planned request flow
and separation of responsibilities.
