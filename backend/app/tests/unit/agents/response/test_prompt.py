from src.agents.planner.schemas import (
    PlannerResponse,
    PlannerTask,
    TaskTypes,
    TravelPreferences,
)
from src.agents.response.prompt import ResponsePrompts


def make_plan(destination: str, travelers: int) -> PlannerResponse:
    return PlannerResponse(
        preferences=TravelPreferences(
            destination=destination,
            travelers=travelers,
        ),
        tasks=[
            PlannerTask(
                task_type=TaskTypes.SEARCH_HOTELS,
                description="Buscar hotéis",
            )
        ],
        missing_information=[],
        requires_clarification=False,
    )


def test_system_prompt_has_required_sections():
    for section in (
        "## Role",
        "## Context",
        "## Communication",
        "## Conversation",
        "## Constraints",
        "## Output",
    ):
        assert section in ResponsePrompts.RESPONSE_SYSTEM_PROMPT


def test_get_response_prompt_includes_message_and_plan():
    plan = make_plan("Paris", 2)
    message = "Na verdade, queremos um hotel cinco estrelas."

    prompt = ResponsePrompts.get_response_prompt(
        user_message=message,
        planner_response=plan,
    )

    assert message in prompt
    assert plan.model_dump_json() in prompt
    assert "## Current Plan" in prompt
    assert "## Current User Message" in prompt
    assert "## Previous Plan" not in prompt


def test_get_response_prompt_includes_previous_plan_when_given():
    previous = make_plan("Paris", 2)
    current = make_plan("Lisboa", 3)

    prompt = ResponsePrompts.get_response_prompt(
        user_message="Minha irmã também vai viajar conosco.",
        planner_response=current,
        previous_plan=previous,
    )

    assert "## Previous Plan" in prompt
    assert previous.model_dump_json() in prompt
    assert current.model_dump_json() in prompt
