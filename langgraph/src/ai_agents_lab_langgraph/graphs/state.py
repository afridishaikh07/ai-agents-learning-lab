"""Typed state shared by LangGraph nodes."""

from typing import Annotated, Any, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class SupervisorState(TypedDict):
    """Conversation state and current-turn specialist metadata."""

    messages: Annotated[list[AnyMessage], add_messages]
    weather_agent_used: bool
    weather_result: dict[str, Any] | None
    order_agent_used: bool
    order_result: str | None
