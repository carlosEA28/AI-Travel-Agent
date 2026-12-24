import asyncio
from collections.abc import AsyncIterator
from contextlib import aclosing
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from starlette.requests import ClientDisconnect
from starlette.types import Receive, Scope, Send

from src.api.dependencies import get_chat_service
from src.api.schemas.chat import ChatRequest, ChatResponse
from src.api.schemas.stream import StreamEvent, StreamEventType
from src.api.services.ChatService import ChatService
from src.api.sse import encode_sse

router = APIRouter(prefix="/chat", tags=["Chat"])


class _ChatStreamResponse(StreamingResponse):
    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # Repeated cancellation can interrupt LangGraph's own async cleanup.
        # Cancel once on disconnect and let the task group await that cleanup.
        try:
            async with asyncio.TaskGroup() as group:
                stream = group.create_task(self.stream_response(send))
                disconnect = group.create_task(self.listen_for_disconnect(receive))
                _, pending = await asyncio.wait(
                    (stream, disconnect), return_when=asyncio.FIRST_COMPLETED
                )
                for task in pending:
                    task.cancel()
        except* OSError as exc:
            raise ClientDisconnect() from exc

        if self.background is not None:
            await self.background()


@router.post(
    "",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Send a message to the travel assistant",
)
async def send_message(
    request: ChatRequest,
    service: Annotated[ChatService, Depends(get_chat_service)],
) -> ChatResponse:
    """Process a user message through the travel planning workflow."""
    return await service.send_message(request)


async def _frames(
    events: AsyncIterator[StreamEvent], thread_id: UUID | None
) -> AsyncIterator[bytes]:
    try:
        async for event in events:
            thread_id = event.thread_id
            yield encode_sse(event)
            if event.event in (StreamEventType.DONE, StreamEventType.ERROR):
                return
    except Exception:  # noqa: BLE001
        # Headers are already sent. Cancellation must still reach the service.
        yield encode_sse(StreamEvent.error(thread_id or uuid4()))


async def _chat_stream(
    request: ChatRequest,
    service: Annotated[ChatService, Depends(get_chat_service)],
) -> AsyncIterator[AsyncIterator[bytes]]:
    # Request teardown also runs if the client disconnects during an ASGI send.
    async with aclosing(service.stream_message(request)) as events:
        yield _frames(events, request.thread_id)


@router.post(
    "/stream",
    response_class=StreamingResponse,
    summary="Stream a reply from the travel assistant",
    responses={
        200: {
            "description": "Ordered chat events ending in done or error.",
            "content": {"text/event-stream": {"schema": {"type": "string"}}},
        }
    },
)
async def stream_message(
    frames: Annotated[AsyncIterator[bytes], Depends(_chat_stream)],
) -> StreamingResponse:
    """Each SSE data field contains a JSON object with event, thread_id and data.

    Expect start, status updates and token fragments, then done or error.
    """
    return _ChatStreamResponse(
        frames,
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache, no-store", "X-Accel-Buffering": "no"},
    )
