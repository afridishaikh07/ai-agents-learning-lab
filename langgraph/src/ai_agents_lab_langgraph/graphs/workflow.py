"""LangGraph workflow construction and compilation."""

from langchain_core.language_models import BaseChatModel
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from ai_agents_lab_langgraph.graphs.nodes import (
    create_order_agent_node,
    create_supervisor_node,
    create_supervisor_response_node,
    create_weather_agent_node,
    route_after_supervisor,
)
from ai_agents_lab_langgraph.graphs.state import SupervisorState
from ai_agents_lab_langgraph.services.model_factory import create_groq_chat_model


def create_supervisor_graph(
    model: BaseChatModel | None = None,
    checkpointer: MemorySaver | None = None,
) -> CompiledStateGraph:
    """Build and compile the Supervisor/Weather workflow."""
    chat_model = model if model is not None else create_groq_chat_model()
    builder = StateGraph(SupervisorState)
    builder.add_node("supervisor", create_supervisor_node(chat_model))
    builder.add_node("weather_agent", create_weather_agent_node(chat_model))
    builder.add_node("order_agent", create_order_agent_node(chat_model))
    builder.add_node("supervisor_response", create_supervisor_response_node(chat_model))
    builder.add_edge(START, "supervisor")
    builder.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "weather_agent": "weather_agent",
            "order_agent": "order_agent",
            "finish": END,
        },
    )
    builder.add_edge("weather_agent", "supervisor_response")
    builder.add_edge("order_agent", "supervisor_response")
    builder.add_edge("supervisor_response", END)
    return builder.compile(checkpointer=checkpointer or MemorySaver())
