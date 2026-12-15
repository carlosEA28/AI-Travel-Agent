from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, Field, field_validator


class TaskTypes(StrEnum):
    SEARCH_FLIGHTS = "SEARCH_FLIGHTS"
    SEARCH_HOTELS = "SEARCH_HOTELS"
    RESEARCH_DESTINATION = "RESEARCH_DESTINATION"
    BUILD_ITINERARY = "BUILD_ITINERARY"
    VALIDATE_BUDGET = "VALIDATE_BUDGET"


class BudgetScope(StrEnum):
    TOTAL_TRIP = "TOTAL_TRIP"
    ACCOMMODATION = "ACCOMMODATION"
    FLIGHTS = "FLIGHTS"
    ACTIVITIES = "ACTIVITIES"
    OTHER = "OTHER"


class AccommodationPreferences(BaseModel):
    type: str | None = None
    star_ratings: list[Annotated[int, Field(strict=True, ge=1, le=5)]] = Field(
        default_factory=list
    )
    location_preference: str | None = None
    breakfast_included: bool | None = None
    amenities: list[str] = Field(default_factory=list)


class TravelPreferences(BaseModel):
    origin: str | None = Field(default=None)
    destination: str | None = Field(default=None)
    departure_date: date | None = Field(default=None)
    return_date: date | None = Field(default=None)
    duration_days: int | None = Field(default=None, gt=0, strict=True)
    budget: Decimal | None = Field(default=None, gt=0, allow_inf_nan=False)
    budget_scope: BudgetScope | None = None
    currency: str | None = Field(default=None, pattern=r"^[A-Z]{3}$")
    travelers: int | None = Field(default=None, gt=0, strict=True)
    interests: list[str] = Field(default_factory=list)
    accommodation: AccommodationPreferences | None = None
    travel_style: str | None = Field(default=None)


class PlannerTask(BaseModel):
    task_type: TaskTypes
    description: str
    dependencies: list[str] = Field(default_factory=list)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("description must not be blank")
        return value


class PlannerResponse(BaseModel):
    """Structured output. Cross-field checks run with the original user input."""

    preferences: TravelPreferences
    tasks: list[PlannerTask]
    missing_information: list[str]
    requires_clarification: bool = Field(strict=True)
    clarification_question: str | None = None
