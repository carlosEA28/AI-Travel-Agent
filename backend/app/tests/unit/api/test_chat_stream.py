import asyncio
from datetime import date
from functools import partial
from unittest.mock import AsyncMock, Mock
from uuid import UUID, uuid4

import pytest
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage, ToolMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import MessagesStreamPart, ValuesStreamPart

from src.agents.planner.schemas import (
    PlannerResponse,
    PlannerTask,
    PlannerTurn,
    TaskTypes,
    TravelPreferences,
)
from src.api.schemas.chat import ChatRequest
from src.api.schemas.stream import StreamEvent, StreamEventType
from src.api.services.ChatService import ChatService
from src.workflows.state import TravelStatus

pytestmark = pytest.mark.asyncio


def expected_event(
    thread_id: UUID, event: StreamEventType, **data: object
) -> StreamEvent:
    return StreamEvent(event=event, thread_id=thread_id, data=data)


@pytest.fixture
def ready_plan() -> PlannerResponse:
    return PlannerResponse(
        preferences=TravelPreferences(destination="Recife"),
        tasks=[
            PlannerTask(
                task_type=TaskTypes.BUILD_ITINERARY, description="Montar roteiro"
            )
        ],
        missing_information=[],
        requires_clarification=False,
    )


async def test_carried_over_ready_status_cannot_authorize_response_chunks(ready_plan):
    thread_id = uuid4()
    request = ChatRequest(message="Quero ir a Recife", thread_id=thread_id)

    async def stream(input, **kwargs):
        (turn,) = input["messages"]
        history = [
            HumanMessage("Quero ir a Recife", id=str(uuid4())),
            AIMessage("Plano anterior"),
        ]
        state = {
            "messages": [*history, turn],
            "previous_plan": None,
            "planner_response": ready_plan,
            "status": TravelStatus.PLAN_READY,
        }
        yield ValuesStreamPart(type="values", ns=(), data=state, interrupts=())
        metadata = {"langgraph_node": "response_node"}
        yield MessagesStreamPart(
            type="messages",
            ns=(),
            data=(AIMessageChunk("Private stale text"), metadata),
        )
        planning = {
            **state,
            "previous_plan": ready_plan,
            "status": TravelStatus.PLANNING,
        }
        yield ValuesStreamPart(type="values", ns=(), data=planning, interrupts=())
        ready = {**planning, "status": TravelStatus.PLAN_READY}
        yield ValuesStreamPart(type="values", ns=(), data=ready, interrupts=())
        for text in ("Seu", " roteiro"):
            yield MessagesStreamPart(
                type="messages", ns=(), data=(AIMessageChunk(text), metadata)
            )
        reply = AIMessage("Seu roteiro")
        yield ValuesStreamPart(
            type="values",
            ns=(),
            data={**ready, "messages": [*history, turn, reply]},
            interrupts=(),
        )

    graph = Mock(spec=CompiledStateGraph)
    graph.astream.side_effect = stream
    events = ChatService(graph).stream_message(request)
    expected = partial(expected_event, thread_id)
    assert [event async for event in events] == [
        expected(StreamEventType.START),
        expected(StreamEventType.STATUS, status="planning"),
        expected(StreamEventType.STATUS, status="generating_response"),
        expected(StreamEventType.TOKEN, text="Seu"),
        expected(StreamEventType.TOKEN, text=" roteiro"),
        expected(
            StreamEventType.DONE,
            status="plan_ready",
            preferences=ready_plan.preferences.model_dump(mode="json"),
        ),
    ]


async def test_ready_turn_streams_first_reply_fragment_before_graph_finishes(
    ready_plan,
):
    thread_id = uuid4()
    request = ChatRequest(message="Quero ir a Recife", thread_id=thread_id)
    finish = asyncio.Event()

    async def stream(input, config, *, stream_mode, version, **kwargs):
        assert config["configurable"]["thread_id"] == str(thread_id)
        assert version == "v2"
        assert {"messages", "values"} <= set(stream_mode)
        (turn,) = input["messages"]
        assert isinstance(turn, HumanMessage)
        assert turn.content == request.message
        assert turn.id and UUID(turn.id).version == 4 and UUID(turn.id) != thread_id

        state = {"messages": [turn], "previous_plan": None}
        yield ValuesStreamPart(type="values", ns=(), data=state, interrupts=())
        yield MessagesStreamPart(
            type="messages",
            ns=(),
            data=(AIMessageChunk("Internal plan"), {"langgraph_node": "planner_node"}),
        )
        planning = {
            **state,
            "planner_response": ready_plan,
            "status": TravelStatus.PLANNING,
        }
        yield ValuesStreamPart(type="values", ns=(), data=planning, interrupts=())
        ready = {**planning, "status": TravelStatus.PLAN_READY}
        yield ValuesStreamPart(type="values", ns=(), data=ready, interrupts=())
        metadata = {"langgraph_node": "response_node"}
        tool = ToolMessage("Private result", tool_call_id="lookup")
        yield MessagesStreamPart(type="messages", ns=(), data=(tool, metadata))
        yield MessagesStreamPart(
            type="messages", ns=(), data=(AIMessageChunk("Seu"), metadata)
        )
        await finish.wait()
        for text in (" ", "roteiro\n", "Recife"):
            yield MessagesStreamPart(
                type="messages", ns=(), data=(AIMessageChunk(text), metadata)
            )
        reply = AIMessage("Seu roteiro\nRecife")
        yield MessagesStreamPart(type="messages", ns=(), data=(reply, metadata))
        yield ValuesStreamPart(
            type="values",
            ns=(),
            data={**ready, "messages": [turn, reply]},
            interrupts=(),
        )

    graph = Mock(spec=CompiledStateGraph)
    graph.astream.side_effect = stream
    events = ChatService(graph).stream_message(request)

    expected = partial(expected_event, thread_id)

    async with asyncio.timeout(2):
        assert await anext(events) == expected(StreamEventType.START)
        assert await anext(events) == expected(
            StreamEventType.STATUS, status="planning"
        )
        assert await anext(events) == expected(
            StreamEventType.STATUS, status="generating_response"
        )
        assert await anext(events) == expected(StreamEventType.TOKEN, text="Seu")
        finish.set()
        assert [event async for event in events] == [
            expected(StreamEventType.TOKEN, text=" "),
            expected(StreamEventType.TOKEN, text="roteiro\n"),
            expected(StreamEventType.TOKEN, text="Recife"),
            expected(
                StreamEventType.DONE,
                status="plan_ready",
                preferences=ready_plan.preferences.model_dump(mode="json"),
            ),
        ]
    graph.astream.assert_called_once()
    graph.ainvoke.assert_not_called()


async def test_clarification_then_ready_fallback_on_same_thread(monkeypatch, mocker):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    from src.agents.planner import agent as planner
    from src.agents.response import agent as response
    from src.workflows.graph import build_travel_graph

    question = "Quantas pessoas vão viajar?"
    reply = "Vou pesquisar voos para duas pessoas."
    preferences = TravelPreferences(
        origin="São Paulo", destination="Recife", departure_date=date(2030, 5, 1)
    )
    planner_model = mocker.patch.object(planner, "get_llm").return_value
    planner_model.with_structured_output.return_value.ainvoke = AsyncMock(
        side_effect=[
            PlannerTurn(
                preferences=preferences,
                tasks=[
                    PlannerTask(
                        task_type=TaskTypes.SEARCH_FLIGHTS, description="Pesquisar voos"
                    )
                ],
                missing_information=["travelers"],
                requires_clarification=True,
                clarification_question=question,
                new_trip=True,
                replace_tasks=True,
                clear_fields=[],
            ),
            PlannerTurn(
                preferences=TravelPreferences(travelers=2),
                tasks=[],
                missing_information=[],
                requires_clarification=False,
                new_trip=False,
                replace_tasks=False,
                clear_fields=[],
            ),
        ]
    )
    response_model = mocker.patch.object(response, "get_llm").return_value
    response_model.ainvoke = AsyncMock(return_value=AIMessage(reply))
    service = ChatService(build_travel_graph())
    request = ChatRequest(message="Quero voos de São Paulo para Recife em 01/05/2030.")
    first = [event async for event in service.stream_message(request)]
    response_model.ainvoke.assert_not_called()
    response_model.ainvoke.assert_not_awaited()
    thread_id = first[0].thread_id
    assert thread_id.version == 4
    follow_up = ChatRequest(message="Duas pessoas.", thread_id=thread_id)
    second = [event async for event in service.stream_message(follow_up)]
    response_model.ainvoke.assert_awaited_once()

    expected = partial(expected_event, thread_id)

    opening = [
        expected(StreamEventType.START),
        expected(StreamEventType.STATUS, status="planning"),
    ]
    assert first == [
        *opening,
        expected(StreamEventType.TOKEN, text=question),
        expected(
            StreamEventType.DONE,
            status="awaiting_clarification",
            preferences=preferences.model_dump(mode="json"),
        ),
    ]
    assert second == [
        *opening,
        expected(StreamEventType.STATUS, status="generating_response"),
        expected(StreamEventType.TOKEN, text=reply),
        expected(
            StreamEventType.DONE,
            status="plan_ready",
            preferences={**preferences.model_dump(mode="json"), "travelers": 2},
        ),
    ]


@pytest.mark.parametrize(
    "failure",
    ["stale", "tool", "blank", "unfinished", "conflict", "missing_suffix", "provider"],
)
async def test_failed_turn_ends_with_one_safe_error(failure, ready_plan):
    thread_id = uuid4()
    request = ChatRequest(message="Quero um roteiro", thread_id=thread_id)
    has_partial_reply = failure in {"conflict", "missing_suffix", "provider"}

    async def stream(input, **kwargs):
        (turn,) = input["messages"]
        if failure == "stale":
            turn = HumanMessage(request.message, id=str(uuid4()))
        state = {
            "messages": [turn],
            "status": TravelStatus.PLANNING,
            "previous_plan": None,
            "planner_response": ready_plan,
        }
        yield ValuesStreamPart(type="values", ns=(), data=state, interrupts=())
        if failure != "unfinished":
            state = {**state, "status": TravelStatus.PLAN_READY}
            yield ValuesStreamPart(type="values", ns=(), data=state, interrupts=())
        if failure == "stale":
            yield MessagesStreamPart(
                type="messages",
                ns=(),
                data=(
                    AIMessageChunk("Private stale text"),
                    {"langgraph_node": "response_node"},
                ),
            )
        if has_partial_reply:
            metadata = {"langgraph_node": "response_node"}
            yield MessagesStreamPart(
                type="messages", ns=(), data=(AIMessageChunk("Seu"), metadata)
            )
            if failure == "provider":
                tool = AIMessageChunk(
                    "Private lookup",
                    tool_call_chunks=[
                        {"name": "lookup", "args": "{}", "id": "call_1", "index": 0}
                    ],
                )
                yield MessagesStreamPart(type="messages", ns=(), data=(tool, metadata))
                yield MessagesStreamPart(
                    type="messages", ns=(), data=(AIMessageChunk(" roteiro"), metadata)
                )
                raise RuntimeError("Private provider details")

        reply = AIMessage("Seu roteiro")
        if failure == "tool":
            reply = AIMessage(
                "Private tool call",
                tool_calls=[{"name": "lookup", "args": {}, "id": "call_1"}],
            )
        elif failure == "blank":
            reply = AIMessage(" \n")
        elif failure == "conflict":
            reply = AIMessage("Outro roteiro")
        yield ValuesStreamPart(
            type="values",
            ns=(),
            data={**state, "messages": [turn, reply]},
            interrupts=(),
        )

    graph = Mock(spec=CompiledStateGraph)
    graph.astream.side_effect = stream
    events = ChatService(graph).stream_message(request)

    expected = partial(expected_event, thread_id)

    assert await anext(events) == expected(StreamEventType.START)
    assert await anext(events) == expected(StreamEventType.STATUS, status="planning")
    if has_partial_reply:
        assert await anext(events) == expected(
            StreamEventType.STATUS, status="generating_response"
        )
        assert await anext(events) == expected(StreamEventType.TOKEN, text="Seu")
        if failure == "provider":
            assert await anext(events) == expected(
                StreamEventType.TOKEN, text=" roteiro"
            )
    assert await anext(events) == expected(
        StreamEventType.ERROR, message="Unable to complete the chat response."
    )
    with pytest.raises(StopAsyncIteration):
        await anext(events)


@pytest.mark.parametrize("stop", ["cancel", "aclose"])
async def test_stopping_after_partial_text_closes_graph_stream(stop, ready_plan):
    waiting = asyncio.Event()
    closed = asyncio.Event()

    async def stream(turn):
        try:
            for status in (TravelStatus.PLANNING, TravelStatus.PLAN_READY):
                state = {
                    "messages": [turn],
                    "status": status,
                    "previous_plan": None,
                    "planner_response": ready_plan,
                }
                yield ValuesStreamPart(type="values", ns=(), data=state, interrupts=())
            yield MessagesStreamPart(
                type="messages",
                ns=(),
                data=(AIMessageChunk("Seu"), {"langgraph_node": "response_node"}),
            )
            waiting.set()
            await asyncio.Event().wait()
        finally:
            closed.set()

    # Keep the iterator alive so only upstream cleanup can satisfy the assertion.
    upstream = None

    def open_stream(input, **kwargs):
        nonlocal upstream
        (turn,) = input["messages"]
        upstream = stream(turn)
        return upstream

    graph = Mock(spec=CompiledStateGraph)
    graph.astream.side_effect = open_stream
    events = ChatService(graph).stream_message(ChatRequest(message="Quero um roteiro"))

    async with asyncio.timeout(2):
        try:
            assert (await anext(events)).event == StreamEventType.START
            assert (await anext(events)).data == {"status": "planning"}
            assert (await anext(events)).data == {"status": "generating_response"}
            token = await anext(events)
            assert token.event == StreamEventType.TOKEN
            assert token.data == {"text": "Seu"}
            if stop == "cancel":
                async with asyncio.TaskGroup() as tasks:
                    pending = tasks.create_task(anext(events))
                    await waiting.wait()
                    pending.cancel()
                    with pytest.raises(asyncio.CancelledError):
                        await pending
            else:
                await events.aclose()
            assert closed.is_set()
            with pytest.raises(StopAsyncIteration):
                await anext(events)
        finally:
            if upstream is not None:
                await upstream.aclose()
