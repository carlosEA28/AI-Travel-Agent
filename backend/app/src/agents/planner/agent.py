import logging

from langchain.messages import HumanMessage, SystemMessage
from pydantic import ValidationError

from src.agents.planner.prompt import PlannerPrompts
from src.agents.planner.schemas import PlannerResponse, TravelPreferences
from src.agents.planner.validation import validate_plan
from src.llm.factory import get_llm

logger = logging.getLogger(__name__)


def plannerAgent(state: TravelPreferences) -> dict:
    budget_scope = state.budget_scope or "null"
    accommodation = (
        state.accommodation.model_dump_json()
        if state.accommodation is not None
        else "null"
    )
    user_request = (
        f"Origin: {state.origin or 'not informed'}. "
        f"Destination: {state.destination or 'not informed'}. "
        f"Departure date: {state.departure_date or 'not informed'}. "
        f"Return date: {state.return_date or 'not informed'}. "
        f"Duration: {state.duration_days or 'not informed'} days. "
        f"Travelers: {state.travelers or 'not informed'}. "
        f"Budget: {state.budget or 'not informed'} {state.currency or ''}. "
        f"Budget scope: {budget_scope}. "
        f"Interests: {', '.join(state.interests) if state.interests else 'not informed'}. "
        f"Accommodation: {accommodation}. "
        f"Travel purpose: {state.travel_purpose or 'null'}. "
        f"Travel pace: {state.travel_pace or 'null'}."
    )

    context = (
        f"Origin: {state.origin or 'not informed'}; "
        f"Destination: {state.destination or 'not informed'}; "
        f"Dates: {state.departure_date or 'not informed'} to "
        f"{state.return_date or 'not informed'}; "
        f"Travelers: {state.travelers or 'not informed'}; "
        f"Budget: {state.budget or 'not informed'} {state.currency or ''}; "
        f"Budget scope: {budget_scope}; "
        f"Interests: {', '.join(state.interests) if state.interests else 'not informed'}."
    )

    messages = [
        SystemMessage(content=PlannerPrompts.PLANNER_SYSTEM_PROMPT),
        HumanMessage(
            content=PlannerPrompts.get_planner_prompt(
                user_request=user_request,
                context=context,
            )
        ),
    ]

    model = get_llm()

    try:
        result = model.with_structured_output(PlannerResponse).invoke(messages)

        if not isinstance(result, PlannerResponse):
            raise TypeError("Invalid structured Planner response")

        return {"Planner": validate_plan(result, requested=state)}

    except ValidationError:
        logger.exception("Malformed structured Planner response")
        return {"Planner": None}
    except Exception:
        logger.exception("Planner failed")
        return {"Planner": None}
