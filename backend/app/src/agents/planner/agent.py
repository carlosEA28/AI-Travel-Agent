from collections.abc import Sequence

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from src.agents.planner.prompt import PlannerPrompts
from src.agents.planner.schemas import PlannerResponse, PlannerTurn
from src.agents.planner.validation import consolidate_turn, validate_plan
from src.llm.factory import get_llm


async def planner_agent(
    user_text: str,
    previous_plan: PlannerResponse | None = None,
    history: Sequence[BaseMessage] | None = None,
) -> PlannerResponse:
    """Plan one turn. History contains only messages before the current request."""
    context = (
        f"Previous plan: {previous_plan.model_dump_json()}"
        if previous_plan is not None
        else ""
    )
    messages = [
        SystemMessage(content=PlannerPrompts.PLANNER_SYSTEM_PROMPT),
        *(history or ()),
        HumanMessage(
            content=PlannerPrompts.get_planner_prompt(
                user_request=user_text, context=context
            )
        ),
    ]
    model = get_llm(max_retries=3).with_structured_output(PlannerTurn)

    response = await model.ainvoke(messages)
    if not isinstance(response, PlannerTurn):
        raise TypeError("Invalid structured Planner response")
    plan = consolidate_turn(response, previous_plan)
    return validate_plan(plan, user_text=user_text)
