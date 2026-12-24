import asyncio
import json
import socket
from collections import deque
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
import pytest
import pytest_asyncio
import uvicorn
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessageChunk
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.outputs import ChatGenerationChunk
from pydantic import Field

from src.agents.planner.schemas import PlannerTask, PlannerTurn, TravelPreferences

pytestmark = pytest.mark.asyncio
TIMEOUT = 5
PRIVATE = "private-planner-only"
RECIFE = "Build an itinerary for Recife."
FOLLOW_UP = "From 2035-06-01 to 2035-06-05."
REQUEST = "Build an itinerary for Recife from 2035-06-01 to 2035-06-05."
DATES = {"departure_date": "2035-06-01", "return_date": "2035-06-05"}
REPLY = ["Recife", " awaits!"]


def itinerary(**preferences: str) -> PlannerTurn:
    return PlannerTurn(
        preferences=TravelPreferences.model_validate(preferences),
        tasks=[PlannerTask(task_type="BUILD_ITINERARY", description=PRIVATE)],
        missing_information=[],
        requires_clarification=False,
        new_trip=False,
        replace_tasks=False,
        clear_fields=[],
    )


class OfflineModel(BaseChatModel):
    turns: deque[PlannerTurn] = Field(default_factory=deque)
    release: asyncio.Event = Field(default_factory=asyncio.Event)
    blocked: asyncio.Event = Field(default_factory=asyncio.Event)
    cancelled: asyncio.Event = Field(default_factory=asyncio.Event)
    cleaned: asyncio.Event = Field(default_factory=asyncio.Event)

    @property
    def _llm_type(self) -> str:
        return "offline"

    def with_structured_output(self, schema):
        return self.bind(planning=True) | PydanticOutputParser(pydantic_object=schema)

    def _generate(self, *args, **kwargs):
        raise AssertionError("Expected async streaming")

    async def _astream(self, messages, *, planning=False, **kwargs):
        if planning:
            yield ChatGenerationChunk(
                message=AIMessageChunk(content=self.turns.popleft().model_dump_json())
            )
            return
        yield ChatGenerationChunk(message=AIMessageChunk(content=REPLY[0]))
        self.blocked.set()
        try:
            await self.release.wait()
        except asyncio.CancelledError:
            self.cancelled.set()
            raise
        finally:
            self.cleaned.set()
        yield ChatGenerationChunk(message=AIMessageChunk(content=REPLY[1]))


@pytest.fixture
def model(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline")
    monkeypatch.setenv("OPENAI_MODEL", "offline")
    monkeypatch.setenv("LANGSMITH_TRACING", "false")
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "false")
    from src.agents.planner import agent as planner
    from src.agents.response import agent as response
    from src.api.dependencies import get_travel_graph
    from src.main import app
    from src.memory.checkpointer import get_checkpointer
    from src.workflows import graph

    model = OfflineModel()
    monkeypatch.setattr(planner, "get_llm", lambda **kwargs: model)
    monkeypatch.setattr(response, "get_llm", lambda **kwargs: model)
    monkeypatch.setattr(graph, "get_checkpointer", get_checkpointer.__wrapped__)
    travel_graph = graph.build_travel_graph()
    monkeypatch.setitem(
        app.dependency_overrides, get_travel_graph, lambda: travel_graph
    )
    return model


@pytest_asyncio.fixture
async def client(model):
    from src.main import app

    ready = asyncio.Event()

    class Server(uvicorn.Server):
        async def startup(self, sockets=None):
            await super().startup(sockets)
            ready.set()

    server = Server(uvicorn.Config(app, log_config=None, timeout_graceful_shutdown=2))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        task = asyncio.create_task(server.serve(sockets=[sock]))
        try:
            async with asyncio.timeout(TIMEOUT):
                await ready.wait()
            async with httpx.AsyncClient(base_url=url, trust_env=False) as client:
                yield client
        finally:
            model.release.set()
            server.should_exit = True
            await asyncio.wait_for(task, TIMEOUT)


async def events(response: httpx.Response) -> AsyncIterator[dict]:
    frame = []
    async for line in response.aiter_lines():
        assert PRIVATE not in line
        if line:
            frame.append(line)
        else:
            name, data = frame
            assert data.startswith("data:")
            event = json.loads(data.removeprefix("data:"))
            assert name == f"event: {event['event']}"
            yield event
            frame = []
    assert not frame


@asynccontextmanager
async def stream(client: httpx.AsyncClient, message: str, **fields):
    async with (
        asyncio.timeout(TIMEOUT),
        client.stream(
            "POST", "/api/v1/chat/stream", json={"message": message, **fields}
        ) as response,
    ):
        assert response.status_code == 200
        assert response.headers["content-type"].split(";")[0] == "text/event-stream"
        yield events(response)


def completed(frames: list[dict], fragments: list[str], status: str) -> dict:
    kinds = [frame["event"] for frame in frames if frame["event"] != "status"]
    assert kinds == ["start", *(["token"] * len(fragments)), "done"]
    assert frames[-1]["event"] == "done"
    assert frames[0]["thread_id"]
    assert {f["thread_id"] for f in frames} == {frames[0]["thread_id"]}
    tokens = [frame["data"] for frame in frames if frame["event"] == "token"]
    assert tokens == [{"text": fragment} for fragment in fragments]
    assert frames[-1]["data"].keys() == {"status", "preferences"}
    assert frames[-1]["data"]["status"] == status
    reply = "".join(fragments)
    for frame in frames:
        if frame["event"] != "token":
            assert reply not in json.dumps(frame["data"], ensure_ascii=False)
    return frames[-1]


async def first_token(incoming: AsyncIterator[dict], model: OfflineModel) -> list[dict]:
    frames = []
    async for frame in incoming:
        frames.append(frame)
        if frame["event"] == "token":
            assert frame["data"] == {"text": "Recife"}
            await model.blocked.wait()
            assert not model.cleaned.is_set()
            return frames
    pytest.fail(f"Expected a token, received {frames}")


async def test_first_token_arrives_while_reply_is_still_generating(client, model):
    model.turns.append(itinerary(destination="Recife", **DATES))
    async with stream(client, REQUEST) as incoming:
        frames = await first_token(incoming, model)
        model.release.set()
        frames.extend([frame async for frame in incoming])
    completed(frames, REPLY, "plan_ready")


async def turn(client, message, fragments, status, **fields):
    async with stream(client, message, **fields) as incoming:
        return completed([frame async for frame in incoming], fragments, status)


async def start_itinerary(client, model):
    model.turns.extend([itinerary(destination="Recife"), itinerary(**DATES)])
    first = await turn(
        client,
        RECIFE,
        ["Could you provide your departure date and return date?"],
        "awaiting_clarification",
    )
    assert first["data"]["preferences"]["destination"] == "Recife"
    return first["thread_id"]


async def test_dates_complete_itinerary_in_same_thread(client, model):
    thread_id = await start_itinerary(client, model)
    model.release.set()
    done = await turn(client, FOLLOW_UP, REPLY, "plan_ready", thread_id=thread_id)
    assert done["thread_id"] == thread_id
    preferences = done["data"]["preferences"]
    assert preferences["destination"] == "Recife"
    assert preferences["departure_date"] == "2035-06-01"
    assert preferences["return_date"] == "2035-06-05"


async def test_dates_without_thread_do_not_inherit_destination(client, model):
    thread_id = await start_itinerary(client, model)
    model.release.set()
    done = await turn(
        client,
        FOLLOW_UP,
        ["Could you provide your destination?"],
        "awaiting_clarification",
    )
    assert done["thread_id"] != thread_id
    assert done["data"]["preferences"]["destination"] is None


async def test_disconnect_cancels_and_cleans_up_pending_reply(client, model):
    model.turns.append(itinerary(destination="Recife", **DATES))
    async with stream(client, REQUEST) as incoming:
        await first_token(incoming, model)
    async with asyncio.timeout(TIMEOUT):
        await model.cancelled.wait()
        await model.cleaned.wait()
    assert not model.release.is_set()
