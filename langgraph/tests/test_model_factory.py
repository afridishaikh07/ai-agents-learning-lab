"""Tests for LangGraph's Groq model configuration."""

import httpx
from ai_agents_lab_langgraph.services.model_factory import _groq_sdk_base_url
from langchain_groq import ChatGroq


def test_groq_model_request_uses_one_openai_api_path() -> None:
    request_urls: list[str] = []

    def respond(request: httpx.Request) -> httpx.Response:
        request_urls.append(str(request.url))
        return httpx.Response(
            200,
            json={
                "id": "mock",
                "object": "chat.completion",
                "created": 0,
                "model": "openai/gpt-oss-120b",
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": "ok"},
                        "finish_reason": "stop",
                    }
                ],
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        model = ChatGroq(
            model="openai/gpt-oss-120b",
            api_key="test-key",
            base_url=_groq_sdk_base_url("https://api.groq.com/openai/v1"),
            http_client=client,
        )
        model.invoke("hello")

    assert request_urls == [
        "https://api.groq.com/openai/v1/chat/completions",
    ]
