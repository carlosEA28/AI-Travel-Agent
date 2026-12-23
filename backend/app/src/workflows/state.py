from enum import StrEnum
from typing import Annotated, NotRequired, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

from src.agents.planner.schemas import PlannerResponse


class TravelStatus(StrEnum):
    PLANNING = "planning"
    AWAITING_CLARIFICATION = "awaiting_clarification"
    PLAN_READY = "plan_ready"


class TravelState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    planner_response: NotRequired[PlannerResponse | None]
    status: NotRequired[TravelStatus]
    previous_plan: PlannerResponse | None
