from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from src.agents.planner.schemas import PlannerResponse, TravelPreferences
from src.api.schemas.chat import ChatRequest, ChatResponse
from src.api.services.ChatService import ChatService
from src.workflows.state import TravelStatus

pytestmark = pytest.mark.asyncio


async def test_new_thread_returns_clarification_and_preferences():
    planner = PlannerResponse(
        preferences=TravelPreferences(destination="Recife"),
        tasks=[],
        missing_information=["travelers"],
        requires_clarification=True,
        clarification_question="Quantas pessoas?",
    )

    async def invoke(state, config):
        (turn,) = state["messages"]
        assert isinstance(turn, HumanMessage)
        assert turn.content == "Quero ir a Recife"
        return {
            "messages": [turn, AIMessage("Quantas pessoas?")],
            "status": TravelStatus.AWAITING_CLARIFICATION,
            "planner_response": planner,
        }

    graph = AsyncMock()
    graph.ainvoke.side_effect = invoke
    response = await ChatService(graph).send_message(
        ChatRequest(message="Quero ir a Recife")
    )
    assert response.thread_id.version == 4
    assert graph.ainvoke.await_args.kwargs["config"] == {
        "configurable": {"thread_id": str(response.thread_id)}
    }
    assert response == ChatResponse(
        thread_id=response.thread_id,
        message="Quantas pessoas?",
        status=TravelStatus.AWAITING_CLARIFICATION,
        preferences=planner.preferences,
    )


async def test_follow_up_returns_latest_reply():
    thread_id = uuid4()

    async def invoke(state, config):
        assert config == {"configurable": {"thread_id": str(thread_id)}}
        return {
            "messages": [
                HumanMessage("Recife"),
                AIMessage("Quantas pessoas?"),
                *state["messages"],
                AIMessage("Processando"),
                AIMessage("Plano pronto"),
            ],
            "status": TravelStatus.PLAN_READY,
        }

    graph = AsyncMock()
    graph.ainvoke.side_effect = invoke
    request = ChatRequest(message="Duas", thread_id=thread_id)
    response = await ChatService(graph).send_message(request)
    assert response.thread_id == thread_id
    assert response.message == "Plano pronto"
    assert response.status == TravelStatus.PLAN_READY
    assert response.preferences is None


@pytest.mark.parametrize("other_turn", [False, True])
async def test_rejects_stale_replies_and_tool_calls(other_turn):
    async def invoke(state, config):
        messages = [HumanMessage("Oi"), AIMessage("Olá"), *state["messages"]]
        messages.append(
            AIMessage(
                content="", tool_calls=[{"id": "1", "name": "lookup", "args": {}}]
            )
        )
        if other_turn:
            messages.extend(
                [HumanMessage("Oi", id="other"), AIMessage("Outra resposta")]
            )
        return {"messages": messages, "status": TravelStatus.PLANNING}

    graph = AsyncMock()
    graph.ainvoke.side_effect = invoke
    expected = "this turn" if other_turn else "No valid assistant response"
    with pytest.raises(ValueError, match=expected):
        await ChatService(graph).send_message(ChatRequest(message="Oi"))


async def test_propagates_graph_errors():
    graph = AsyncMock()
    graph.ainvoke.side_effect = TimeoutError("Graph timeout")
    with pytest.raises(TimeoutError, match="Graph timeout"):
        await ChatService(graph).send_message(ChatRequest(message="Oi"))
