from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from langchain_core.messages import AIMessage

from src.workflows.state import TravelStatus


@pytest.mark.asyncio
async def test_chat_route(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    from src.api.dependencies import get_travel_graph
    from src.main import app

    graph = AsyncMock()

    async def invoke(state, config):
        return {
            "messages": [*state["messages"], AIMessage("When?")],
            "status": TravelStatus.AWAITING_CLARIFICATION,
        }

    graph.ainvoke.side_effect = invoke
    monkeypatch.setitem(app.dependency_overrides, get_travel_graph, lambda: graph)
    thread = str(uuid4())
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/v1/chat", json={"message": "Rome", "thread_id": thread}
        )
        invalid = await client.post(
            "/api/v1/chat", json={"message": "Rome", "thread_id": "bad"}
        )
    assert invalid.status_code == 422
    assert response.status_code == 200
    assert response.json() == {
        "message": "When?",
        "thread_id": thread,
        "status": "awaiting_clarification",
        "preferences": None,
    }
    graph.ainvoke.assert_awaited_once()
    assert graph.ainvoke.await_args.args[0]["messages"][0].text == "Rome"
