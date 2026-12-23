from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from langgraph.graph.state import CompiledStateGraph

from src.api.services.ChatService import ChatService
from src.workflows.graph import build_travel_graph


@lru_cache(maxsize=1)
def get_travel_graph() -> CompiledStateGraph:
    return build_travel_graph()


def get_chat_service(
    graph: Annotated[CompiledStateGraph, Depends(get_travel_graph)],
) -> ChatService:
    return ChatService(graph=graph)
