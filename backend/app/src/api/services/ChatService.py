from collections.abc import AsyncGenerator
from contextlib import AsyncExitStack
from typing import cast
from uuid import UUID, uuid4

from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import MessagesStreamPart

from src.api.schemas.chat import ChatRequest, ChatResponse
from src.api.schemas.stream import StreamEvent, StreamEventType
from src.workflows.state import TravelState, TravelStatus


class ChatService:
    def __init__(self, graph: CompiledStateGraph) -> None:
        self.graph = graph

    @staticmethod
    def _new_turn(request: ChatRequest) -> tuple[UUID, HumanMessage, RunnableConfig]:
        thread_id = request.thread_id or uuid4()
        config: RunnableConfig = {"configurable": {"thread_id": str(thread_id)}}
        turn = HumanMessage(content=request.message, id=str(uuid4()))
        return thread_id, turn, config

    async def send_message(self, request: ChatRequest) -> ChatResponse:
        thread_id, turn, config = self._new_turn(request)
        state = await self.graph.ainvoke({"messages": [turn]}, config=config)
        return self._response(thread_id, turn, cast(TravelState, state))

    async def stream_message(self, request: ChatRequest) -> AsyncGenerator[StreamEvent]:
        """Stream one turn, closing the graph when the consumer stops early."""
        thread_id, turn, config = self._new_turn(request)

        def event(kind: StreamEventType, **data: object) -> StreamEvent:
            return StreamEvent(event=kind, thread_id=thread_id, data=data)

        yield event(StreamEventType.START)
        yield event(StreamEventType.STATUS, status="planning")

        state: TravelState | None = None
        fragments: list[str] = []
        planned = ready = False
        try:
            stream = self.graph.astream(
                {"messages": [turn]},
                config=config,
                stream_mode=["messages", "values"],
                version="v2",
            )
            async with AsyncExitStack() as cleanup:
                if close := getattr(stream, "aclose", None):
                    cleanup.push_async_callback(close)
                async for part in stream:
                    if part["type"] == "values":
                        state = part["data"]
                        # The initial checkpoint can still say PLAN_READY for a prior turn.
                        status = self._pending_status(state, turn)
                        ready = planned and status == TravelStatus.PLAN_READY
                        planned = status == TravelStatus.PLANNING
                        continue
                    if not ready or part["type"] != "messages":
                        continue
                    text = self._reply_text(part)
                    if not text:
                        continue
                    if not fragments:
                        yield event(
                            StreamEventType.STATUS, status="generating_response"
                        )
                    fragments.append(text)
                    yield event(StreamEventType.TOKEN, text=text)

            if state is None:
                raise ValueError("No final graph state received.")
            response = self._response(thread_id, turn, state)
            if response.status not in (
                TravelStatus.PLAN_READY,
                TravelStatus.AWAITING_CLARIFICATION,
            ):
                raise ValueError("Incomplete chat turn.")
            if fragments and (
                response.status != TravelStatus.PLAN_READY
                or "".join(fragments) != response.message
            ):
                raise ValueError("Streamed text does not match the final reply.")
            done = response.model_dump(mode="json", include={"status", "preferences"})
        except Exception:  # noqa: BLE001
            # Provider errors may contain private data. Cancellation still propagates.
            yield event(
                StreamEventType.ERROR, message="Unable to complete the chat response."
            )
            return

        if not fragments:
            if response.status == TravelStatus.PLAN_READY:
                yield event(StreamEventType.STATUS, status="generating_response")
            yield event(StreamEventType.TOKEN, text=response.message)
        yield event(StreamEventType.DONE, **done)

    @staticmethod
    def _pending_status(state: TravelState, turn: HumanMessage) -> TravelStatus | None:
        messages = state.get("messages", [])
        last = messages[-1] if messages else None
        if isinstance(last, HumanMessage) and last.id == turn.id:
            return state.get("status")
        return None

    @staticmethod
    def _reply_text(part: MessagesStreamPart) -> str:
        message, metadata = part["data"]
        if (
            metadata.get("langgraph_node") != "response_node"
            or not isinstance(message, AIMessageChunk)
            or message.tool_call_chunks
            or message.tool_calls
            or message.invalid_tool_calls
        ):
            return ""
        return message.text

    @staticmethod
    def _response(
        thread_id: UUID, turn: HumanMessage, state: TravelState
    ) -> ChatResponse:
        messages = state.get("messages", [])

        last = messages[-1] if messages else None

        if not isinstance(last, AIMessage) or last.tool_calls or not last.text.strip():
            raise ValueError("No valid assistant response received.")

        human = next(
            (msg for msg in reversed(messages) if isinstance(msg, HumanMessage)),
            None,
        )

        if human is None or human.id != turn.id:
            raise ValueError("Assistant response does not belong to this turn.")

        planner = state.get("planner_response")

        return ChatResponse(
            thread_id=thread_id,
            message=last.text,
            status=state["status"],
            preferences=planner.preferences if planner else None,
        )
