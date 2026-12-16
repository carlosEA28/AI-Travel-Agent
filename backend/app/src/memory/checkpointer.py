from functools import lru_cache

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from src.agents.planner.schemas import (
    AccommodationPreferences,
    AccommodationType,
    BudgetScope,
    PlannerResponse,
    PlannerTask,
    TaskTypes,
    TravelPace,
    TravelPreferences,
    TravelPurpose,
)
from src.workflows.state import TravelStatus


@lru_cache(maxsize=1)
def get_checkpointer() -> InMemorySaver:
    """Return the shared in-memory LangGraph checkpointer."""
    serde = JsonPlusSerializer(
        allowed_msgpack_modules=(
            PlannerResponse,
            PlannerTask,
            TravelPreferences,
            AccommodationPreferences,
            AccommodationType,
            BudgetScope,
            TaskTypes,
            TravelPace,
            TravelPurpose,
            TravelStatus,
        ),
        pickle_fallback=False,
    )
    return InMemorySaver(serde=serde)
