"""Thread-scoped LangGraph invocation service."""

import threading
from dataclasses import dataclass
from typing import Any

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.state import CompiledStateGraph

from ai_agents_lab_langgraph.graphs.workflow import create_supervisor_graph


class AgentConfigurationError(RuntimeError):
    """Raised when the LangGraph cannot be configured."""


class AgentInvocationError(RuntimeError):
    """Raised when the LangGraph cannot complete an invocation."""


@dataclass(frozen=True)
class AgentChatResult:
    """Supervisor response and current-turn specialist metadata."""

    response: str
    weather_agent_used: bool
    order_agent_used: bool


class LangGraphAgentService:
    """Owns an in-memory checkpointer and graph for the API process."""

    def __init__(self) -> None:
        self._checkpointer = MemorySaver()
        self._graph: CompiledStateGraph | None = None
        self._graph_lock = threading.Lock()
        self._thread_locks: dict[str, threading.Lock] = {}
        self._thread_locks_lock = threading.Lock()
        self._closed = False

    def chat(self, message: str, thread_id: str) -> AgentChatResult:
        """Invoke the graph using LangGraph's thread-scoped checkpoint config."""
        graph = self._get_graph()
        thread_lock = self._get_thread_lock(thread_id)
        with thread_lock:
            try:
                state = graph.invoke(
                    {
                        "messages": [HumanMessage(content=message)],
                        "weather_agent_used": False,
                        "weather_result": None,
                        "order_agent_used": False,
                        "order_result": None,
                    },
                    config={"configurable": {"thread_id": thread_id}},
                )
            except Exception as error:
                raise AgentInvocationError("The LangGraph invocation failed.") from error

        messages = state.get("messages", [])
        if not messages:
            raise AgentInvocationError("The LangGraph returned no response.")
        response = _message_text(messages[-1].content)
        if not response:
            raise AgentInvocationError("The LangGraph returned an empty response.")

        return AgentChatResult(
            response=response,
            weather_agent_used=state.get("weather_agent_used") is True,
            order_agent_used=state.get("order_agent_used") is True,
        )

    def close(self) -> None:
        """Stop serving new requests and release per-thread synchronization state."""
        with self._graph_lock:
            self._closed = True
            self._graph = None
        with self._thread_locks_lock:
            self._thread_locks.clear()

    def _get_graph(self) -> CompiledStateGraph:
        with self._graph_lock:
            if self._closed:
                raise AgentConfigurationError("The LangGraph service is closed.")
            if self._graph is None:
                try:
                    self._graph = create_supervisor_graph(checkpointer=self._checkpointer)
                except Exception as error:
                    raise AgentConfigurationError("The LangGraph model is not configured.") from error
            return self._graph

    def _get_thread_lock(self, thread_id: str) -> threading.Lock:
        with self._thread_locks_lock:
            return self._thread_locks.setdefault(thread_id, threading.Lock())


def _message_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        text_blocks = [
            block["text"]
            for block in content
            if isinstance(block, dict) and isinstance(block.get("text"), str)
        ]
        return "\n".join(text_blocks).strip()
    return str(content).strip()
