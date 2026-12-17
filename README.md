# AI Agents Learning Lab

An educational monorepo for building and comparing supervisor agents with Weather and Order specialists using **Strands Agents** and **LangGraph**. A Next.js interface sends requests to a FastAPI backend; the chosen framework coordinates Groq-backed language models, a shared Open-Meteo weather client, and a JSON-backed order service.

The project is intended to make agent concepts concrete: compare an SDK-managed agent that chooses registered tools with a graph whose state, nodes, and routing are explicit in code.

> **Implementation status:** Both framework chat endpoints, agent discovery, shared weather and order services, and the framework-switching UI are implemented. The frontend includes specialist usage badges and an orders modal. Conversation state is held in memory. Automated Python and frontend test suites, database-backed persistence, authentication, and deployment configuration are not currently implemented.

## Contents

- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Architecture](#architecture)
- [Request lifecycle](#request-lifecycle)
- [Strands implementation](#strands-implementation)
- [LangGraph implementation](#langgraph-implementation)
- [Strands and LangGraph compared](#strands-and-langgraph-compared)
- [Shared `common` package](#shared-common-package)
- [FastAPI backend](#fastapi-backend)
- [Nextjs frontend](#nextjs-frontend)
- [Conversation memory and threads](#conversation-memory-and-threads)
- [Local development](#local-development)
- [Deployment guidance](#deployment-guidance)
- [Troubleshooting](#troubleshooting)
- [Learning roadmap](#learning-roadmap)

## Technology stack

The versions below are the versions currently pinned by the lockfiles, where available. Package manifests specify compatible version ranges for Python dependencies; update dependencies through the workspace and refresh `uv.lock` rather than assuming these versions never change.

| Technology | Current version / requirement | Responsibility |
|---|---:|---|
| Python | `>=3.11` | Backend, shared contracts, and agent implementations |
| FastAPI | `0.168.1` locked | HTTP API, request validation, CORS, and app lifecycle |
| Uvicorn | `0.57.0` locked | ASGI development server |
| Strands Agents | `1.70.0` locked | Agent objects, model integration, and decorated tools |
| LangGraph | `1.3.3` locked | Explicit graph state, nodes, routing, and checkpointing |
| `langchain-groq` | `1.2.1` locked | LangChain chat-model adapter for Groq |
| Groq | Groq OpenAI-compatible API | LLM provider used by both implementations |
| Open-Meteo | External HTTP APIs | City geocoding and current weather data; no API key is used by this project |
| Pydantic / Pydantic Settings | `2.14.4` / `2.16.4` locked | Typed HTTP/weather data and environment-backed settings |
| Requests | `2.34.2` locked | HTTP requests from the shared Open-Meteo client |
| Next.js / React | `16.5.2` / `19.3.1` locked | Web app, routing, and interactive chat UI |
| TypeScript | `^5` | Frontend types |
| Tailwind CSS | `4.3.3` | Frontend styling |
| `react-markdown` / `remark-gfm` | `^10.1.0` / `^4.0.1` | Markdown and GitHub-Flavored Markdown rendering |
| uv | Workspace manager | Python dependency resolution, locking, and editable workspace packages |
| Ruff / pytest | `>=0.9` / `>=8.3` | Configured Python lint/format and test tools; tests have not yet been added |
| ESLint | `^10` | Frontend linting |

The Python workspace is declared in the root [`pyproject.toml`](pyproject.toml), individual package dependencies are declared in each package's `pyproject.toml`, and resolved versions are recorded in [`uv.lock`](uv.lock). Frontend dependencies and scripts are in [`frontend/package.json`](frontend/package.json) and `frontend/package-lock.json`.

## Repository structure

This tree lists the source and configuration files relevant to running and understanding the application. Cache files and generated build output are intentionally omitted.

```text
.
├── .gitignore
├── README.md
├── pyproject.toml                   # uv workspace and shared development tools
├── uv.lock                          # resolved Python dependency versions
├── backend/
│   ├── .env.example                 # backend-only environment variables
│   ├── pyproject.toml               # FastAPI app package
│   ├── app/
│   │   ├── main.py                  # app, lifespan, CORS, routers, /health
│   │   ├── api/v1/
│   │   │   ├── agents.py            # cross-framework discovery
│   │   │   ├── langgraph.py         # LangGraph chat endpoint
│   │   │   └── strands.py           # Strands chat and discovery endpoints
│   │   └── schemas/
│   │       ├── agents.py            # discovery response models
│   │       └── strands.py           # Strands and health HTTP models
│   └── tests/
│       └── __init__.py              # no automated tests are present yet
├── common/
│   ├── pyproject.toml
│   └── src/ai_agents_lab_common/
│       ├── config/settings.py       # shared Groq settings and defaults
│       ├── data/
│       │   └── orders.json          # JSON-backed order data
│       ├── schemas/
│       │   ├── chat.py              # shared HTTP chat contracts
│       │   └── weather.py           # typed weather data/result models
│       └── services/
│           ├── order_service.py     # load and update order data
│           └── weather_client.py    # shared Open-Meteo integration
├── docs/
│   └── architecture.md              # earlier, high-level architecture note
├── frontend/
│   ├── .env.example                 # public backend URL
│   ├── AGENTS.md                    # Next.js agent/development guidance
│   ├── README.md                    # create-next-app starter documentation
│   ├── eslint.config.mjs
│   ├── next.config.ts
│   ├── package.json
│   ├── package-lock.json
│   ├── tsconfig.json
│   ├── app/
│   │   ├── page.tsx                 # chat UI, state, and API requests
│   │   ├── layout.tsx               # root layout and metadata
│   │   └── globals.css              # global styles and Tailwind import
│   ├── components/chat/
│   │   └── markdown-renderer.tsx    # assistant Markdown rendering
│   └── public/                      # static SVG assets
├── langgraph/
│   ├── pyproject.toml
│   └── src/ai_agents_lab_langgraph/
│       ├── graphs/
│       │   ├── state.py             # typed graph state
│       │   ├── nodes.py             # supervisor/weather/final nodes
│       │   └── workflow.py          # graph edges and compilation
│       ├── prompts/
│       │   ├── order_prompt.py
│       │   ├── supervisor_prompt.py
│       │   └── weather_prompt.py
│       ├── services/
│       │   ├── agent_service.py     # thread-scoped graph invocation
│       │   └── model_factory.py     # ChatGroq creation
│       └── tools/
│           ├── order_api.py         # LangChain order-management tools
│           ├── order_routing.py     # model-facing order route schema
│           └── weather_routing.py   # model-facing weather route schema
└── strands/
    ├── pyproject.toml
    └── src/ai_agents_lab_strands/
        ├── agents/
        │   ├── order_agent.py       # specialist Order Agent
        │   ├── supervisor_agent.py  # supervisor Agent and registered tools
        │   └── weather_agent.py     # specialist Agent
        ├── prompts/
        │   ├── order_prompt.py
        │   ├── supervisor_prompt.py
        │   └── weather_prompt.py
        ├── services/
        │   ├── agent_service.py     # per-thread Agent sessions and locks
        │   └── model_factory.py     # OpenAIModel configured for Groq
        └── tools/
            ├── order_agent_tool.py  # supervisor-to-Order-Agent tool
            ├── order_api_tool.py    # Order Agent data/action tools
            ├── weather_agent_tool.py # supervisor-to-agent tool
            └── weather_api_tool.py   # specialist-to-weather-data tool
```

The `langgraph` and `strands` directories are separate Python distributions. Their import package names are `ai_agents_lab_langgraph` and `ai_agents_lab_strands`; this avoids shadowing the installed `langgraph` framework. Some package directories (such as LangGraph's `agents/` and `nodes/`) currently contain only `__init__.py`; the active LangGraph implementation is under `graphs/`.

The [`docs/architecture.md`](docs/architecture.md) file is an earlier high-level design note. It contains planned-state wording that predates the current integrations; use this README and the linked source files for the implemented behavior.

## Architecture

```mermaid
flowchart LR
    User[User] --> Browser[Browser]
    Browser --> UI[Next.js chat UI]
    UI -->|POST /api/v1/strands/chat| StrandsRoute[FastAPI Strands route]
    UI -->|POST /api/v1/langgraph/chat| GraphRoute[FastAPI LangGraph route]
    StrandsRoute --> Strands[Strands service and Supervisor Agent]
    GraphRoute --> Graph[LangGraph service and compiled graph]
    Strands -->|LLM requests| Groq[Groq API]
    Graph -->|LLM requests| Groq
    Strands -->|weather tool path| CommonWeather[Shared Open-Meteo client]
    Graph -->|weather node path| CommonWeather
    CommonWeather --> Geo[Open-Meteo geocoding API]
    CommonWeather --> Forecast[Open-Meteo forecast API]
    API[FastAPI app] -. owns shared configuration and schemas .-> Common[common package]
    Strands -. uses .-> Common
    Graph -. uses .-> Common
    StrandsRoute --> API
    GraphRoute --> API
```

In plain English:

1. The browser displays a single chat UI. The user chooses Strands or LangGraph.
2. The Next.js page sends the current message and, after the first response, that framework's `thread_id` to FastAPI.
3. FastAPI validates the JSON, selects the framework-specific service based on the URL, and returns a shared response shape.
4. The selected supervisor uses Groq to answer directly or route a current-weather request to its weather specialist.
5. Both specialists use the same framework-independent Open-Meteo client in `common`.
6. FastAPI returns the answer and execution metadata; the UI displays both.

The Groq API key belongs only in the backend process environment. `NEXT_PUBLIC_*` variables are available to browser-side frontend code, so putting a secret there would expose it to every visitor. The frontend receives only the backend base URL and normal chat responses.

## Request lifecycle

```mermaid
sequenceDiagram
    actor User
    participant UI as Next.js page
    participant API as FastAPI
    participant Service as Selected framework service
    participant Supervisor as Supervisor
    participant Weather as Weather specialist
    participant Data as Shared Open-Meteo client
    participant Groq as Groq API

    User->>UI: Enter message and select framework
    UI->>API: POST framework chat route with message and optional thread_id
    API->>API: Validate Pydantic request and assign UUID if thread_id is absent
    API->>Service: chat(message, thread_id)
    Service->>Supervisor: Invoke using thread-scoped context
    Supervisor->>Groq: Determine response or weather route

    alt General question
        Groq-->>Supervisor: Direct answer
    else Current-weather request
        Groq-->>Supervisor: Select weather route or tool
        Supervisor->>Weather: Delegate request
        Weather->>Data: Resolve city and retrieve current conditions
        Data->>Data: Call Open-Meteo geocoding, then forecast API
        Data-->>Weather: Typed result or explicit unavailable/ambiguous result
        Weather->>Groq: Summarize returned provider data
        Groq-->>Weather: Grounded weather summary
        Weather-->>Supervisor: Specialist result
        Supervisor->>Groq: Produce final response
        Groq-->>Supervisor: Final response
    end

    Supervisor-->>Service: Response and current-turn tool metadata
    Service-->>API: Chat result
    API-->>UI: Return framework, response, thread_id, and metadata
    UI-->>User: Render Markdown response and Weather Agent badge if applicable
```

### Chat contract

Both chat endpoints accept the shared [`ChatRequest`](common/src/ai_agents_lab_common/schemas/chat.py) contract:

```json
{
  "message": "What is the current weather in Mumbai, India?",
  "thread_id": "optional-conversation-id"
}
```

`message` is required, trimmed, non-whitespace, and limited to 10,000 characters. `thread_id` is optional and, when supplied, must be non-empty after trimming and no longer than 128 characters. If omitted, the API creates a UUID. The endpoint URL selects the framework; the request body does not contain a framework selector.

Successful responses use the shared [`ChatResponse`](common/src/ai_agents_lab_common/schemas/chat.py) shape. This example shows the schema, not a promised model output:

```json
{
  "framework": "strands",
  "response": "<assistant response>",
  "thread_id": "<returned conversation id>",
  "metadata": {
    "supervisor_agent": true,
    "weather_agent_used": true,
    "order_agent_used": false
  }
}
```

`framework` is either `strands` or `langgraph`. `weather_agent_used` and `order_agent_used` are set from that request's execution path; they are not inferred from the user's wording. For a general question they are normally `false`. The frontend shows each specialist badge only when the backend reports that specialist was used.

## Strands implementation

Strands represents the supervisor and specialist as `strands.Agent` instances, with tools registered on the agent that can use them.

### Model configuration

[`common/config/settings.py`](common/src/ai_agents_lab_common/config/settings.py) is the central configuration source. It reads `GROQ_API_KEY` as a Pydantic `SecretStr`, and provides defaults for:

- Model: `openai/gpt-oss-120b`
- OpenAI-compatible base URL: `https://api.groq.com/openai/v1`

[`strands/services/model_factory.py`](strands/src/ai_agents_lab_strands/services/model_factory.py) creates Strands' `OpenAIModel` with temperature `1` and `max_tokens` `2048`. The separate [`langgraph/services/model_factory.py`](langgraph/src/ai_agents_lab_langgraph/services/model_factory.py) uses LangChain's `ChatGroq` with the same shared key, model, base URL, and generation limits. `get_settings()` is cached for the lifetime of the Python process.

The Groq SDK used by LangChain adds `/openai/v1` to its request path, so the LangGraph model factory removes that suffix from the shared base URL before creating the client. Strands uses the full OpenAI-compatible base URL directly.

### Agents and tools

- [`agents/supervisor_agent.py`](strands/src/ai_agents_lab_strands/agents/supervisor_agent.py) creates `supervisor_agent` and registers `weather_agent_tool`.
- [`agents/weather_agent.py`](strands/src/ai_agents_lab_strands/agents/weather_agent.py) creates `weather_agent` with the weather-focused system prompt and the `get_current_weather` tool.
- [`agents/order_agent.py`](strands/src/ai_agents_lab_strands/agents/order_agent.py) creates `order_agent` with order-management tools.
- [`tools/order_agent_tool.py`](strands/src/ai_agents_lab_strands/tools/order_agent_tool.py) delegates order requests to the specialist and records `order_agent_used`.
- [`tools/order_api_tool.py`](strands/src/ai_agents_lab_strands/tools/order_api_tool.py) exposes JSON-backed order lookup and update actions.
- [`prompts/supervisor_prompt.py`](strands/src/ai_agents_lab_strands/prompts/supervisor_prompt.py) tells the supervisor to answer general questions itself, delegate current weather, and not invent conditions.
- [`prompts/weather_prompt.py`](strands/src/ai_agents_lab_strands/prompts/weather_prompt.py) requires weather claims to be grounded in tool results.
- [`prompts/order_prompt.py`](strands/src/ai_agents_lab_strands/prompts/order_prompt.py) constrains order retrieval and mutation behavior.

The actual delegation chain is:

```mermaid
flowchart TD
    User[User message] --> Supervisor[Strands Supervisor Agent]
    Supervisor --> Decide{Model selects a tool?}
    Decide -->|No| Answer[Direct response]
    Decide -->|weather_agent_tool| AgentTool[weather_agent_tool]
    AgentTool --> Specialist[Create and invoke Weather Agent]
    Specialist --> DataTool[get_current_weather]
    DataTool --> Client[common.lookup_current_weather]
    Client --> OpenMeteo[Open-Meteo geocoding and forecast APIs]
    OpenMeteo --> Client
    Client --> DataTool
    DataTool --> Specialist
    Specialist --> AgentTool
    AgentTool --> Supervisor
    Supervisor --> Answer
```

[`tools/weather_agent_tool.py`](strands/src/ai_agents_lab_strands/tools/weather_agent_tool.py) is decorated as a Strands tool. It receives the requested city, creates and invokes the Weather Agent, and returns that specialist's text to the supervisor. Its `ToolContext` is used to set `invocation_state["weather_agent_used"]` when the specialist is actually invoked. Missing-city input and specialist failures produce a clear unavailable response; failures are logged without exposing internal exception details to the user.

The Weather Agent's [`get_current_weather`](strands/src/ai_agents_lab_strands/tools/weather_api_tool.py) tool calls the shared weather client and returns its structured result as JSON. The language model summarizes that data; it must not fill in missing weather facts from memory.

### Strands thread sessions

[`StrandsAgentService`](strands/src/ai_agents_lab_strands/services/agent_service.py) owns a mapping from `thread_id` to a `_ThreadSession`. The first request for a thread creates one Supervisor Agent; later requests with the same ID reuse that Agent instance. The Agent's in-process conversation context can therefore continue without the browser resending every earlier message.

Each thread session has a lock so two simultaneous requests for the same thread do not mutate the same Agent context at once. A different thread ID creates an independent Agent. The FastAPI lifespan calls `close()` at shutdown, which cleans up those agents. This is process memory, not a database: a backend restart clears the sessions, and different worker processes do not share them. There is no session expiry or persistent Strands store configured.

## LangGraph implementation

LangGraph expresses the workflow as a directed graph over a typed state. The supervisor still uses an LLM to choose whether the request needs weather, but code controls the available nodes and the conditional transition.

### State, nodes, and edges

[`graphs/state.py`](langgraph/src/ai_agents_lab_langgraph/graphs/state.py) defines `SupervisorState`:

- `messages`: LangChain messages, combined with LangGraph's `add_messages` reducer.
- `weather_agent_used`: whether the specialist path ran for the current request.
- `weather_result`: structured weather lookup data for the current request, or `None`.
- `order_agent_used`: whether the Order Agent path ran for the current request.
- `order_result`: specialist order response text, or `None`.

[`graphs/nodes.py`](langgraph/src/ai_agents_lab_langgraph/graphs/nodes.py) contains the node factories:

1. **`supervisor`** — invokes the Groq model with the supervisor prompt and a bound `delegate_weather` tool schema.
2. **`weather_agent`** — reads the model's weather tool call, invokes the shared weather client, asks the model to summarize successful data with the weather prompt, and appends a `ToolMessage`.
3. **`order_agent`** — reads the model's order route call and runs bound order-management tools until the specialist produces a final response.
4. **`supervisor_response`** — invokes the supervisor model again with the specialist result in the message history to create the final response.

[`graphs/workflow.py`](langgraph/src/ai_agents_lab_langgraph/graphs/workflow.py) builds and compiles the graph:

```mermaid
flowchart TD
    Start((START)) --> supervisor[supervisor]
    supervisor --> Route{route_after_supervisor}
    Route -->|finish: no weather tool call| End((END))
    Route -->|weather_agent: tool call selected| weather_agent[weather_agent]
    weather_agent --> supervisor_response[supervisor_response]
    supervisor_response --> End
```

`delegate_weather` in [`tools/weather_routing.py`](langgraph/src/ai_agents_lab_langgraph/tools/weather_routing.py) provides a model-facing tool name, description, and arguments. The graph binds that schema to the supervisor model. The graph does **not** use a generic `ToolNode` to execute this function: `route_after_supervisor` inspects the returned `AIMessage.tool_calls`, the `weather_agent` graph node performs the weather lookup, and that node adds a matching `ToolMessage` to the state. This explicit route makes the specialist path visible in the graph.

Order requests use the same explicit-routing pattern. [`tools/order_routing.py`](langgraph/src/ai_agents_lab_langgraph/tools/order_routing.py) defines `delegate_order`, [`tools/order_api.py`](langgraph/src/ai_agents_lab_langgraph/tools/order_api.py) provides the LangChain order-management tools, and [`prompts/order_prompt.py`](langgraph/src/ai_agents_lab_langgraph/prompts/order_prompt.py) guides specialist behavior. The `order_agent` node executes those tools and records `order_agent_used` and the specialist result in graph state.

### Compilation and checkpointing

`create_supervisor_graph()` compiles a `StateGraph` with a `MemorySaver` checkpointer by default. [`LangGraphAgentService`](langgraph/src/ai_agents_lab_langgraph/services/agent_service.py) owns one `MemorySaver` and lazily creates the compiled graph on the first chat request. Each graph invocation passes:

```python
config={"configurable": {"thread_id": thread_id}}
```

The checkpointer associates graph state (including conversation messages) with that thread ID. On a later request, the graph resumes the checkpointed state and `add_messages` combines the incoming user message with the conversation. The service resets the current-turn weather metadata on each invocation, then returns the final message and that turn's `weather_agent_used` value.

Graph state is the values the nodes read and update while executing. Conversation history is the `messages` portion of that state. A checkpoint is a saved snapshot of state associated with a thread. Here the checkpointer is `MemorySaver`, so checkpoints are held only in this process's memory and are lost after restart. It is not PostgreSQL or other durable storage. A same-thread lock prevents concurrent invocations for that thread within this service process; it does not coordinate across multiple workers.

## Strands and LangGraph compared

Both implementations give the user a supervisor, an optional weather specialist, Groq-backed answers, the same weather provider, and the same HTTP response contract. Their main difference is how the orchestration is represented.

| Concept | Strands | LangGraph |
|---|---|---|
| Agent creation | `strands.Agent` instances built by factory functions | Nodes invoke a shared LangChain chat model; the weather specialist is a graph node, not a separate LangGraph `Agent` object |
| Supervisor | A Strands Agent configured with a system prompt and registered tools | A supervisor graph node invoking the model with the supervisor prompt |
| Weather specialist | Separate Weather Agent instance with its own prompt and weather-data tool | `weather_agent` node that calls the shared weather client and uses the model to summarize data |
| Tool execution | Strands tool decorator and tool-calling loop | Model emits a bound `delegate_weather` call; graph routing selects a node that performs the lookup and returns a `ToolMessage` |
| Workflow orchestration | Primarily managed by the Strands Agent runtime | Explicit `StateGraph`, node functions, and edges |
| Routing | Model chooses whether to call a registered tool | Model's tool-call output is inspected by `route_after_supervisor`, which chooses an edge |
| State management | Agent-owned message/context state | Explicit `SupervisorState` TypedDict with a messages reducer and metadata |
| Conversation memory | Reuse the same Agent instance for a thread | Reuse checkpointed graph state for a `thread_id` |
| Thread management | Service maps thread IDs to agents and locks | Service passes thread ID through LangGraph's configurable checkpoint key and locks per thread |
| Persistence | In-memory Agent sessions | In-memory `MemorySaver` checkpoints |
| Error handling | Service maps setup/invocation errors; tool returns a safe unavailable message on specialist failure | Service maps setup/invocation errors; shared weather client returns typed unavailable outcomes |
| Useful learning focus | Agent/tool abstractions and model-directed tool use | State transitions, explicit routing, node boundaries, and checkpointing |

These are not competing user experiences; they are two ways to build the same application behavior. Strands makes the Agent runtime and its tools central. LangGraph makes the state machine and its transitions central.

## Shared `common` package

[`common/`](common/) contains code that does not need to know which orchestration framework is calling it:

- [`config/settings.py`](common/src/ai_agents_lab_common/config/settings.py): Groq API key, model ID, and base URL.
- [`schemas/chat.py`](common/src/ai_agents_lab_common/schemas/chat.py): validated chat request and response models, including execution metadata.
- [`schemas/weather.py`](common/src/ai_agents_lab_common/schemas/weather.py): Pydantic models for resolved locations, current conditions, and lookup status.
- [`data/orders.json`](common/src/ai_agents_lab_common/data/orders.json): JSON-backed order records.
- [`services/order_service.py`](common/src/ai_agents_lab_common/services/order_service.py): load, retrieve, cancel, and update order records.
- [`services/weather_client.py`](common/src/ai_agents_lab_common/services/weather_client.py): Open-Meteo geocoding and current-weather requests.

Keeping these contracts and integrations shared means both frameworks use the same provider logic and compatible API shapes. Framework-specific prompts, Strands Agent objects, LangGraph state/nodes, and checkpointers remain in their own packages because they depend on their respective frameworks and orchestration patterns.

The weather client queries Open-Meteo's geocoding endpoint to resolve a city, then the forecast endpoint's `current` fields for temperature, apparent temperature, humidity, precipitation, weather code, and wind speed. It requests automatic time-zone handling, maps known WMO codes to condition descriptions, and uses a 10-second HTTP timeout. A query can result in `success`, `not_found`, `ambiguous`, or `unavailable`; ambiguous locations include candidates so the assistant can ask the user to clarify. The service requires no Open-Meteo API key in this implementation.

## FastAPI backend

The entry point is [`backend/app/main.py`](backend/app/main.py). It:

- Creates one `StrandsAgentService` and one `LangGraphAgentService` in the FastAPI lifespan and stores them on `app.state`.
- Closes both services during application shutdown.
- Enables CORS for the configured `FRONTEND_ORIGIN` (defaults to `http://localhost:3000`), with credentials and `GET`/`POST` methods.
- Registers the framework and discovery routers.
- Exposes `GET /health`, a simple process-liveness response. It does not check Groq or Open-Meteo availability.

The model-backed agents/graph are initialized lazily by the services when their first chat call arrives. This lets health and discovery requests work without eagerly constructing an LLM client. Route functions obtain the service from `request.app.state`; the HTTP layer does not implement framework routing logic itself.

### Implemented routes

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Basic API process health |
| `POST` | `/api/v1/strands/chat` | Send a message to the Strands supervisor |
| `GET` | `/api/v1/strands/agents` | List Strands agents |
| `POST` | `/api/v1/langgraph/chat` | Send a message to the LangGraph supervisor |
| `GET` | `/api/v1/agents` | List available frameworks and their agents |
| `GET` | `/api/v1/orders` | Return orders for the Order Agent and frontend modal |

There is no `/api/v1/langgraph/agents` route. The cross-framework discovery route is `/api/v1/agents`.

The Strands route and response models are in [`backend/app/api/v1/strands.py`](backend/app/api/v1/strands.py) and [`backend/app/schemas/strands.py`](backend/app/schemas/strands.py). LangGraph uses the common chat response model in [`backend/app/api/v1/langgraph.py`](backend/app/api/v1/langgraph.py). Framework discovery models are in [`backend/app/schemas/agents.py`](backend/app/schemas/agents.py).

Example requests (the weather request needs valid Groq configuration and makes live Groq/Open-Meteo calls):

```bash
curl http://localhost:8000/health

curl http://localhost:8000/api/v1/agents

curl -X POST http://localhost:8000/api/v1/strands/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"What is the current weather in Mumbai, India?"}'

curl -X POST http://localhost:8000/api/v1/langgraph/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Explain what an AI agent is.","thread_id":"learning-session-1"}'
```

Malformed input is rejected by FastAPI/Pydantic with HTTP `422`. A missing/invalid agent configuration maps to `503`; an agent invocation failure maps to `502`. These responses use safe public messages rather than returning internal exception details. Open-Meteo lookup failures are represented as weather-unavailable results for the agents to explain.

## Next.js frontend

The application is a Next.js App Router project. The main interactive page is [`frontend/app/page.tsx`](frontend/app/page.tsx); shared Markdown formatting is handled by [`frontend/components/chat/markdown-renderer.tsx`](frontend/components/chat/markdown-renderer.tsx). [`frontend/app/layout.tsx`](frontend/app/layout.tsx) defines the document layout and metadata, and [`frontend/app/globals.css`](frontend/app/globals.css) imports Tailwind and sets global styles.

The page:

- Offers Strands and LangGraph selectors.
- Maintains separate in-memory message lists and thread IDs for the two frameworks. Switching framework shows that framework's previous UI conversation.
- Sends `POST /api/v1/${framework}/chat` to the `NEXT_PUBLIC_API_BASE_URL` backend.
- Sends only the latest message and that framework's thread ID; the server-side agent/checkpointer supplies prior context.
- Displays a loading indicator, API/validation errors, assistant Markdown, and the Weather Agent badge when `metadata.weather_agent_used` is true.
- Displays the Order Agent badge when `metadata.order_agent_used` is true.
- Provides **View orders** to open a modal populated from `GET /api/v1/orders`.
- Disables framework switching and reset while a request is running.
- Clears both framework conversations and IDs when **New conversation** is selected.

The selected framework's UI history and thread ID live only in React state. They are not written to local storage, cookies, or a backend database. Reloading the page therefore loses the browser's copy of those IDs and histories.

## Conversation memory and threads

A **conversation** is the sequence of messages and related execution state for one interaction. A **`thread_id`** is its identifier. On the first chat request the frontend omits the ID; FastAPI creates a UUID and returns it. The frontend saves that ID for later requests to the same framework. The ID lets the backend find the appropriate in-memory context, so the browser does not need to resend all earlier messages.

```mermaid
flowchart LR
    User[User] --> UI[Framework-specific UI conversation]
    UI -->|message + thread_id| API[FastAPI]
    API -->|Strands ID| StrandsMap[thread_id -> reused Agent]
    API -->|LangGraph ID| GraphSaver[thread_id -> MemorySaver checkpoint]
    StrandsMap --> StrandsHistory[Agent context in process memory]
    GraphSaver --> GraphHistory[Graph messages/state in process memory]
    New[New conversation] --> UI
    New -->|clears both UI IDs| UI
```

| Behavior | Strands | LangGraph |
|---|---|---|
| How a thread is found | `StrandsAgentService` looks up the ID in its session map | `LangGraphAgentService` passes the ID to the graph's checkpointer config |
| What preserves context | The same Supervisor Agent instance is reused | `MemorySaver` restores checkpointed `SupervisorState` |
| New ID | Creates a new Agent session | Starts a separate graph checkpoint thread |
| Browser sends full history? | No; it sends the new message and ID | No; it sends the new message and ID |
| After backend restart | Agent sessions are gone | In-memory checkpoints are gone |
| Across separate framework choices | Separate frontend histories and IDs | Separate frontend histories and IDs |

Selecting **New conversation** clears the UI state for both frameworks. It does not call a server endpoint to delete old sessions; those remain in process memory until a restart (or, for Strands, service shutdown). The services do not currently implement per-thread deletion, expiration, or durable storage. The UI also does not persist thread IDs across a page reload.

For production-grade memory, use a persistent checkpoint/session store, define retention and expiration, associate threads with authenticated users, authorize every thread lookup, and account for multiple backend workers. A shared durable store is needed if requests for one thread can reach different processes. None of those production features is configured here.

## Local development

### Prerequisites

- Python `3.11` or newer.
- Node.js `20.9.0` or newer (the installed Next.js package declares `>=20.9.0`).
- npm.
- [uv](https://docs.astral.sh/uv/) for the Python workspace.
- A Groq API key for chat requests. Health and agent discovery do not need a key.

### Install dependencies

From the repository root:

```bash
uv sync --all-packages
```

This installs all editable Python workspace packages and the root development tools from the shared lockfile.

In the frontend directory:

```bash
cd frontend
npm ci
```

`npm ci` installs from the committed `package-lock.json`.

### Configure environment variables

Create local files from the checked-in examples:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

Set `GROQ_API_KEY` in `backend/.env`. The checked-in example contains no credential. The backend environment variables are:

| Variable | Required? | Meaning |
|---|---|---|
| `GROQ_API_KEY` | Yes for chat | Secret API key read by the backend model configuration |
| `GROQ_MODEL` | No | Model ID; blank or unset uses `openai/gpt-oss-120b` |
| `GROQ_BASE_URL` | No | Optional override; defaults to `https://api.groq.com/openai/v1` |
| `FRONTEND_ORIGIN` | No | Single allowed browser origin for CORS; defaults to `http://localhost:3000` |

`GROQ_BASE_URL` is supported by the settings code but is not included in the example file. The frontend variable is:

| Variable | Meaning |
|---|---|
| `NEXT_PUBLIC_API_BASE_URL` | FastAPI base URL, default example `http://localhost:8000` |

Only the backend should receive the Groq secret. `NEXT_PUBLIC_API_BASE_URL` is intentionally public. The backend settings are read from process environment; the Uvicorn command below explicitly loads `backend/.env`.

### Run the backend

From the repository root:

```bash
uv run --package ai-agents-lab-api uvicorn app.main:app \
  --reload --env-file backend/.env
```

The API is available at `http://localhost:8000`. Check process health with:

```bash
curl http://localhost:8000/health
```

### Run the frontend

In a second terminal:

```bash
cd frontend
npm run dev
```

Open `http://localhost:3000`. If the frontend and backend use different hostnames or ports, update `NEXT_PUBLIC_API_BASE_URL` and `FRONTEND_ORIGIN` to match, then restart the relevant process.

### Checks and tests

Python lint and format checks:

```bash
uv run ruff check backend common langgraph strands
uv run ruff format --check backend common langgraph strands
```

Frontend checks:

```bash
cd frontend
npm run lint
npm run build
```

The workspace includes pytest, so the intended Python test command is:

```bash
uv run pytest
```

At present, `backend/tests/` contains only `__init__.py`; there are no Python test cases in the packages, and no frontend test script is defined. Pytest may therefore exit with its “no tests collected” status until tests are added. Unit tests that mock Groq and Open-Meteo are a future task, not a capability to assume exists.

## Deployment guidance

The repository does not include deployment manifests or a configured production environment. The following is a **recommendation**, not an already deployed setup:

```mermaid
flowchart LR
    Browser[User browser] --> Vercel[Next.js frontend on Vercel]
    Vercel -->|HTTPS; NEXT_PUBLIC_API_BASE_URL| API[FastAPI on Python hosting]
    API -->|backend secret| Groq[Groq API]
    API --> OpenMeteo[Open-Meteo]
    API --> Storage[(Future shared persistent session/checkpoint store)]
```

For a deployment:

- Host the frontend on Vercel or another Next.js-compatible platform.
- Host FastAPI on a Python-capable platform and configure its start command and health check.
- Set `NEXT_PUBLIC_API_BASE_URL` to the deployed API origin at frontend build/runtime configuration as required by the host.
- Store `GROQ_API_KEY` in the backend's secret manager/environment, never in the frontend.
- Set `FRONTEND_ORIGIN` to the exact deployed frontend origin. The current backend CORS setup accepts one configured origin.
- Use HTTPS for browser-to-backend requests.

Before production, address these implementation limits:

- **In-memory state:** Strands sessions and LangGraph `MemorySaver` checkpoints disappear when a backend process restarts. Multiple workers have separate state. Use a shared durable store/checkpointer.
- **Session lifecycle:** There is no thread expiration or per-thread deletion endpoint; in-memory state may grow for the life of a process.
- **Identity and authorization:** There is no authentication or ownership check for thread IDs. Add user authentication and bind every thread to its owner.
- **Abuse prevention:** Rate limiting, quotas, and request-size/usage controls beyond schema validation are not configured.
- **Operations:** Add structured monitoring, metrics, tracing, provider latency/error monitoring, and alerting. Existing logs are primarily exception logs.
- **CORS and secrets:** Configure exact production origins and use the platform's secret-management facilities.
- **Resilience:** Decide how to handle provider timeouts, retries, model changes, and graceful degradation under load.

## Troubleshooting

| Symptom | Likely cause and action |
|---|---|
| Chat returns `503` or says the agent is not configured | Check that `GROQ_API_KEY` is set in `backend/.env` and that Uvicorn was started with `--env-file backend/.env`. Restart after changing environment variables. |
| Groq rejects the request or the model is unavailable | Check `GROQ_MODEL` against the models enabled for your Groq account. An empty value selects the configured default. Check provider status, API key validity, quotas, and rate limits. |
| Weather is reported unavailable | Open-Meteo is a live external dependency. Check network access and try again. The shared client uses a 10-second timeout and returns an unavailable result rather than inventing conditions. |
| Weather lookup asks you to clarify a location | Multiple geocoding results matched. Include a country or region, for example `Mumbai, India`. |
| Frontend says it cannot connect to the API | Confirm FastAPI is running, `NEXT_PUBLIC_API_BASE_URL` points to its origin, and the browser can reach that URL. Restart Next.js after changing `.env.local`. |
| Browser console reports a CORS error | Set backend `FRONTEND_ORIGIN` to the exact frontend origin, including scheme and port. `localhost` and `127.0.0.1` are different origins. Restart FastAPI. |
| Python imports fail or the wrong package is imported | Run `uv sync --all-packages` from the repository root and use the `uv run --package ai-agents-lab-api ...` backend command. Import package names are prefixed (`ai_agents_lab_langgraph`, `ai_agents_lab_strands`). |
| `uv` reports a lock or dependency mismatch | Run `uv sync --all-packages`. If dependency manifests were intentionally changed, regenerate and review `uv.lock` with `uv lock`. |
| A thread loses its earlier context | Reuse the same `thread_id` with the same framework and backend process. A new ID starts a new context; a backend restart clears current in-memory context. |
| Strands and LangGraph show different conversations | This is intentional: the UI maintains separate histories and thread IDs for each framework. |
| Chat fails after the backend has multiple workers | Each worker has its own in-memory sessions/checkpoints. For multi-worker continuity, configure a shared persistent session/checkpointer backend. |

## Learning roadmap

The following are useful next steps, but are **not implemented** by this repository yet:

1. Add automated unit and API tests with mocked Groq and Open-Meteo responses.
2. Add streaming responses and incremental UI rendering.
3. Replace process-local memory with a durable LangGraph checkpointer and an appropriate persistent Strands session strategy (for example, backed by PostgreSQL).
4. Add authentication, per-user thread ownership, retention, and session deletion.
5. Add more specialist agents and compare delegation patterns across frameworks.
6. Explore retrieval-augmented generation (RAG) and vector databases.
7. Add human approval steps and human-in-the-loop workflows.
8. Add observability, tracing, evaluation, and regression datasets.
9. Add rate limiting, deployment manifests, and production health/readiness checks.

For the detailed source of truth, start with [`backend/app/main.py`](backend/app/main.py), the framework routes, the two framework service modules, and the shared weather client. The concise architecture note is at [`docs/architecture.md`](docs/architecture.md).
