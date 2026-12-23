from uuid import UUID

from pydantic import BaseModel

from src.agents.planner.schemas import TravelPreferences
from src.workflows.state import TravelStatus


class ChatResponse(BaseModel):
    message: str
    thread_id: UUID
    status: TravelStatus
    preferences: TravelPreferences | None
