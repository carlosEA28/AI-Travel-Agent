from typing import Literal

from src.workflows.state import TravelState


def route_after_planner(
    state: TravelState,
) -> Literal["clarification", "plan_ready"]:
    """Determine the next node based on the planner response."""

    response = state.get("planner_response")

    if response is None:
        raise ValueError("No planner response found")

    if response.requires_clarification:
        return "clarification"

    return "plan_ready"
