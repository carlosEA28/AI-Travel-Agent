import json
from uuid import uuid4

import pytest

from src.api.schemas.stream import StreamEvent, StreamEventType
from src.api.sse import encode_sse

TOKEN_TEXT = '  São Paulo é "incrível" ✈️\nevent: done'


@pytest.mark.parametrize(
    ("kind", "payload"),
    [
        (StreamEventType.START, {}),
        (StreamEventType.STATUS, {"status": "planning"}),
        (StreamEventType.TOKEN, {"text": TOKEN_TEXT}),
        (
            StreamEventType.DONE,
            {"status": "plan_ready", "preferences": {"travelers": 2}},
        ),
        (StreamEventType.ERROR, {"message": "Unable to complete the chat response."}),
    ],
)
def test_encode_sse_preserves_complete_event_in_one_utf8_frame(
    kind: StreamEventType, payload: dict[str, object]
) -> None:
    thread_id = uuid4()
    event = StreamEvent(event=kind, thread_id=thread_id, data=payload)

    frame = encode_sse(event)

    assert isinstance(frame, bytes)
    name, data, blank, end = frame.decode("utf-8").split("\n")
    assert name == f"event: {kind.value}"
    assert blank == end == ""
    assert data.startswith("data: ")
    if kind == StreamEventType.TOKEN:
        assert "São Paulo" in data
        assert "✈️" in data
    assert json.loads(data.removeprefix("data: ")) == {
        "event": kind.value,
        "thread_id": str(thread_id),
        "data": payload,
    }


def test_consecutive_frames_decode_independently() -> None:
    thread_id = uuid4()
    token = StreamEvent(
        event=StreamEventType.TOKEN, thread_id=thread_id, data={"text": TOKEN_TEXT}
    )
    done = StreamEvent(
        event=StreamEventType.DONE, thread_id=thread_id, data={"status": "plan_ready"}
    )

    stream = encode_sse(token) + encode_sse(done)

    first, second, end = stream.split(b"\n\n")
    assert end == b""
    for frame, expected in [(first, token), (second, done)]:
        name, data = frame.split(b"\n")
        assert name == f"event: {expected.event.value}".encode()
        assert StreamEvent.model_validate_json(data.removeprefix(b"data: ")) == expected
