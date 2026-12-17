"""Thread-scoped execution service for the Strands supervisor."""

import threading
from dataclasses import dataclass, field

from ai_agents_lab_strands.agents.supervisor_agent import create_supervisor_agent
from strands import Agent


class AgentConfigurationError(RuntimeError):
    """Raised when an agent cannot be configured."""


class AgentInvocationError(RuntimeError):
    """Raised when the Supervisor cannot complete an invocation."""


@dataclass(frozen=True)
class AgentChatResult:
    """Supervisor response and execution metadata for one user turn."""

    response: str
    weather_agent_used: bool
    order_agent_used: bool


@dataclass
class _ThreadSession:
    """Mutable Strands conversation state isolated to one thread."""

    agent: Agent
    lock: threading.Lock = field(default_factory=threading.Lock)


class StrandsAgentService:
    """Owns per-thread Supervisor instances for the lifetime of the API process."""

    def __init__(self) -> None:
        self._sessions: dict[str, _ThreadSession] = {}
        self._sessions_lock = threading.Lock()
        self._closed = False

    def chat(self, message: str, thread_id: str) -> AgentChatResult:
        """Run one user turn with the Supervisor associated with a thread."""
        session = self._get_or_create_session(thread_id)
        with session.lock:
            invocation_state: dict[str, object] = {
                "weather_agent_used": False,
                "order_agent_used": False,
            }
            try:
                result = session.agent(message, invocation_state=invocation_state)
            except Exception as error:
                raise AgentInvocationError("The Strands Supervisor invocation failed.") from error

            response = str(result).strip()
            if not response:
                raise AgentInvocationError("The Strands Supervisor returned an empty response.")

            return AgentChatResult(
                response=response,
                weather_agent_used=invocation_state["weather_agent_used"] is True,
                order_agent_used=invocation_state["order_agent_used"] is True,
            )

    def close(self) -> None:
        """Release resources held by thread-scoped agents."""
        with self._sessions_lock:
            sessions = list(self._sessions.values())
            self._sessions.clear()
            self._closed = True

        for session in sessions:
            session.agent.cleanup()

    def _get_or_create_session(self, thread_id: str) -> _ThreadSession:
        with self._sessions_lock:
            if self._closed:
                raise AgentConfigurationError("The Strands agent service is closed.")

            session = self._sessions.get(thread_id)
            if session is not None:
                return session

            try:
                session = _ThreadSession(agent=create_supervisor_agent())
            except Exception as error:
                raise AgentConfigurationError("The Strands model is not configured.") from error

            self._sessions[thread_id] = session
            return session
