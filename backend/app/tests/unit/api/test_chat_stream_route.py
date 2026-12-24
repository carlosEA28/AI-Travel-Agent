import asyncio
import json
from unittest.mock import Mock
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from src.api.schemas.chat import ChatRequest
from src.api.schemas.stream import StreamEvent, StreamEventType
from src.api.services.ChatService import ChatService

pytestmark = pytest.mark.asyncio
PATH = "/api/v1/chat/stream"
SAFE_MESSAGE = "Unable to complete the chat response."


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    from src.main import app

    return app


@pytest.fixture
def service(app, monkeypatch):
    from src.api.dependencies import get_chat_service

    fake = Mock(spec=ChatService)
    monkeypatch.setitem(app.dependency_overrides, get_chat_service, lambda: fake)
    return fake


@pytest.fixture
def client(app):
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


def event(thread_id, kind, **data):
    return StreamEvent(event=kind, thread_id=thread_id, data=data)


async def post_stream(app, payload, *, version="2.4", incoming=None, on_frame=None):
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": version},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": PATH,
        "query_string": b"",
        "headers": [(b"content-type", b"application/json")],
    }
    if incoming is None:
        incoming = asyncio.Queue()
    incoming.put_nowait({"type": "http.request", "body": json.dumps(payload).encode()})
    frames = []
    pending = b""

    async def send(message):
        nonlocal pending
        if message["type"] == "http.response.start":
            assert message["status"] == 200
            headers = dict(message["headers"])
            assert headers[b"content-type"].split(b";")[0] == b"text/event-stream"
            assert b"no-cache" in headers[b"cache-control"]
            return

        pending += message.get("body", b"")
        while b"\n\n" in pending:
            frame, pending = pending.split(b"\n\n", 1)
            name, data = frame.decode().splitlines()
            decoded = json.loads(data.removeprefix("data: "))
            assert name == f"event: {decoded['event']}"
            frames.append(decoded)
            if decoded["event"] == "token":
                assert message.get("more_body")
            if on_frame:
                on_frame(decoded)

    async with asyncio.timeout(5):
        await app(scope, incoming.get, send)

    assert pending == b""
    return frames


async def test_chat_stream_delivers_token_before_turn_finishes(app, service):
    request = ChatRequest(message="Rome", thread_id=uuid4())
    token_received = asyncio.Event()

    async def stream(turn):
        yield event(turn.thread_id, StreamEventType.START)
        yield event(turn.thread_id, StreamEventType.STATUS, status="planning")
        yield event(turn.thread_id, StreamEventType.TOKEN, text="Olá")
        await token_received.wait()
        yield event(
            turn.thread_id,
            StreamEventType.DONE,
            status="awaiting_clarification",
            preferences=None,
        )

    def observe(frame):
        if frame["event"] == "token":
            token_received.set()

    service.stream_message.side_effect = stream
    frames = await post_stream(app, request.model_dump(mode="json"), on_frame=observe)

    service.stream_message.assert_called_once_with(request)
    assert frames == [
        {"event": kind, "thread_id": str(request.thread_id), "data": data}
        for kind, data in [
            ("start", {}),
            ("status", {"status": "planning"}),
            ("token", {"text": "Olá"}),
            ("done", {"status": "awaiting_clarification", "preferences": None}),
        ]
    ]


@pytest.mark.parametrize("payload", [{"message": "Rome", "thread_id": "bad"}, {}])
async def test_invalid_stream_request_rejected_before_turn(client, service, payload):
    async with asyncio.timeout(5), client:
        response = await client.post(PATH, json=payload)

    assert response.status_code == 422
    service.stream_message.assert_not_called()


async def test_openapi_describes_chat_stream_as_sse(client):
    async with asyncio.timeout(5), client:
        response = await client.get("/openapi.json")

    responses = response.json()["paths"][PATH]["post"]["responses"]
    assert set(responses["200"]["content"]) == {"text/event-stream"}


async def test_disconnect_cancels_pending_turn_and_closes_stream(app, service):
    incoming = asyncio.Queue()
    cancelled = asyncio.Event()
    closed = asyncio.Event()

    async def stream(turn):
        try:
            yield event(turn.thread_id, StreamEventType.START)
            incoming.put_nowait({"type": "http.disconnect"})
            await asyncio.Future()
        except asyncio.CancelledError:
            cancelled.set()
            raise
        finally:
            closed.set()

    service.stream_message.side_effect = stream
    frames = await post_stream(
        app,
        {"message": "Rome", "thread_id": str(uuid4())},
        version="2.3",
        incoming=incoming,
    )

    assert cancelled.is_set()
    assert closed.is_set()
    assert [frame["event"] for frame in frames] == ["start"]


async def test_token_send_failure_closes_stream_before_request_exits(app, service):
    from starlette.requests import ClientDisconnect

    thread_id = uuid4()
    closed = asyncio.Event()
    attempted = []

    async def stream():
        try:
            yield event(thread_id, StreamEventType.START)
            yield event(thread_id, StreamEventType.TOKEN, text="Olá")
            yield event(thread_id, StreamEventType.DONE, status="plan_ready")
        finally:
            closed.set()

    def disconnect(frame):
        attempted.append(frame["event"])
        if frame["event"] == "token":
            raise OSError("client disconnected")

    # Keep a strong reference so garbage collection cannot close the iterator for us.
    events = stream()
    service.stream_message.return_value = events
    try:
        with pytest.raises((ClientDisconnect, OSError)):
            await post_stream(
                app,
                {"message": "Rome", "thread_id": str(thread_id)},
                on_frame=disconnect,
            )
        assert attempted == ["start", "token"]
        assert closed.is_set()
    finally:
        await events.aclose()


@pytest.mark.parametrize(
    ("terminal", "data", "extra"),
    [
        (StreamEventType.ERROR, {"message": SAFE_MESSAGE}, StreamEventType.DONE),
        (StreamEventType.DONE, {"status": "plan_ready"}, StreamEventType.ERROR),
    ],
)
async def test_stream_stops_at_first_terminal_event(
    app, service, terminal, data, extra
):
    thread_id = uuid4()

    async def stream(turn):
        yield event(thread_id, StreamEventType.START)
        yield event(thread_id, terminal, **data)
        yield event(thread_id, extra)

    service.stream_message.side_effect = stream
    frames = await post_stream(app, {"message": "Rome"})

    assert frames == [
        {"event": "start", "thread_id": str(thread_id), "data": {}},
        {"event": terminal.value, "thread_id": str(thread_id), "data": data},
    ]


async def test_partial_reply_ends_with_safe_error_on_service_thread(app, service):
    thread_id = uuid4()

    async def stream(turn):
        assert turn.thread_id is None
        yield event(thread_id, StreamEventType.START)
        yield event(thread_id, StreamEventType.TOKEN, text="Olá")
        raise RuntimeError("private provider details")

    service.stream_message.side_effect = stream
    frames = await post_stream(app, {"message": "Rome"})

    assert frames == [
        {"event": "start", "thread_id": str(thread_id), "data": {}},
        {"event": "token", "thread_id": str(thread_id), "data": {"text": "Olá"}},
        {
            "event": "error",
            "thread_id": str(thread_id),
            "data": {"message": SAFE_MESSAGE},
        },
    ]
    service.stream_message.assert_called_once()
