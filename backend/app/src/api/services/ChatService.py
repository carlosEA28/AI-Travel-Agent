from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph

from src.api.schemas.chat import ChatRequest, ChatResponse
from src.workflows.state import TravelState


class ChatService:
    def __init__(self, graph: CompiledStateGraph) -> None:
        self.graph = graph

    async def send_message(self, request: ChatRequest) -> ChatResponse:
        thread_id = request.thread_id or uuid4()

        config: RunnableConfig = {"configurable": {"thread_id": str(thread_id)}}

        turn = HumanMessage(content=request.message, id=str(uuid4()))

        state: TravelState = await self.graph.ainvoke(
            {"messages": [turn]},
            config=config,
        )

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
