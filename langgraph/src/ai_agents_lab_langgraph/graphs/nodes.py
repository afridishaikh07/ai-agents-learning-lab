"""Supervisor and Weather Agent graph nodes."""

from typing import Any

from ai_agents_lab_common.services.weather_client import lookup_current_weather
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

from ai_agents_lab_langgraph.graphs.state import SupervisorState
from ai_agents_lab_langgraph.prompts.supervisor_prompt import SUPERVISOR_SYSTEM_PROMPT
from ai_agents_lab_langgraph.prompts.weather_prompt import WEATHER_SYSTEM_PROMPT
from ai_agents_lab_langgraph.tools.weather_routing import delegate_weather


def create_supervisor_node(model: BaseChatModel) -> Any:
    """Create a node that answers general requests or emits a weather route tool call."""
    model_with_weather_tool = model.bind_tools([delegate_weather])

    def supervisor_node(state: SupervisorState) -> dict[str, list[AIMessage]]:
        messages = [
            SystemMessage(content=SUPERVISOR_SYSTEM_PROMPT),
            *state["messages"],
        ]
        response = model_with_weather_tool.invoke(messages)
        if not isinstance(response, AIMessage):
            raise TypeError("The supervisor model returned an invalid message.")
        return {"messages": [response]}

    return supervisor_node


def route_after_supervisor(state: SupervisorState) -> str:
    """Route to the specialist only when the model selected its tool."""
    last_message = state["messages"][-1]
    if isinstance(last_message, AIMessage) and any(
        tool_call.get("name") == delegate_weather.name
        for tool_call in last_message.tool_calls
    ):
        return "weather_agent"
    return "finish"


def create_weather_agent_node(model: BaseChatModel) -> Any:
    """Create the specialist node that fetches and summarizes provider data."""

    def weather_agent_node(state: SupervisorState) -> dict[str, Any]:
        last_message = state["messages"][-1]
        if not isinstance(last_message, AIMessage):
            raise TypeError("The weather route did not contain a supervisor tool call.")

        tool_call = next(
            (
                item
                for item in last_message.tool_calls
                if item.get("name") == delegate_weather.name
            ),
            None,
        )
        if tool_call is None or not isinstance(tool_call.get("id"), str):
            raise ValueError("The supervisor weather tool call was incomplete.")

        arguments = tool_call.get("args")
        if not isinstance(arguments, dict):
            raise TypeError("The supervisor weather tool arguments were invalid.")

        city = arguments.get("city")
        country = arguments.get("country")
        if not isinstance(city, str) or not city.strip():
            return _weather_tool_result(
                tool_call["id"],
                "Please provide a city name so I can look up current weather.",
                weather_result=None,
            )

        weather_result = lookup_current_weather(
            city,
            country=country if isinstance(country, str) else None,
        )
        specialist_response = _summarize_weather(model, city, weather_result.model_dump(mode="json"))

        return _weather_tool_result(
            tool_call["id"],
            specialist_response,
            weather_result=weather_result.model_dump(mode="json"),
        )

    return weather_agent_node


def create_supervisor_response_node(model: BaseChatModel) -> Any:
    """Create the final supervisor node after the specialist returns."""

    def supervisor_response_node(state: SupervisorState) -> dict[str, list[AIMessage]]:
        messages = [
            SystemMessage(content=SUPERVISOR_SYSTEM_PROMPT),
            *state["messages"],
        ]
        response = model.invoke(messages)
        if not isinstance(response, AIMessage):
            raise TypeError("The supervisor model returned an invalid final response.")
        return {"messages": [response]}

    return supervisor_response_node


def _summarize_weather(
    model: BaseChatModel,
    city: str,
    weather_result: dict[str, Any],
) -> str:
    if weather_result["status"] != "success":
        return str(weather_result.get("message") or "Current weather is unavailable.")

    response = model.invoke(
        [
            SystemMessage(content=WEATHER_SYSTEM_PROMPT),
            HumanMessage(
                content=(
                    f"User asked for current weather in {city}. "
                    "Provider data:\n"
                    f"{weather_result}"
                )
            ),
        ]
    )
    if not isinstance(response, AIMessage):
        raise TypeError("The Weather Agent model returned an invalid message.")
    return _message_text(response.content)


def _weather_tool_result(
    tool_call_id: str,
    response: str,
    weather_result: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "messages": [
            ToolMessage(
                content=response,
                name=delegate_weather.name,
                tool_call_id=tool_call_id,
            )
        ],
        "weather_agent_used": True,
        "weather_result": weather_result,
    }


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
