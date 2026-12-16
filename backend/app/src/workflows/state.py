from enum import StrEnum
from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage

from src.agents.planner.schemas import PlannerResponse
from langgraph.graph.message import add_messages


class TravelStatus(StrEnum):
    PLANNING = "planning"
    AWAITING_CLARIFICATION = "awaiting_clarification"
    PLAN_READY = "plan_ready"


class TravelState(TypedDict):
    messages: Annotated[list[AnyMessage],add_messages]
    planner_response: PlannerResponse | None
    status: TravelStatus
