from datetime import date

import pytest

from src.agents.planner.schemas import (
    PlannerResponse,
    PlannerTask,
    TaskTypes,
    TravelPreferences,
)
from src.agents.planner.validation import validate_plan


def plan_for(*tasks, missing=(), question=None, clarify=False, **preferences):
    return PlannerResponse(
        preferences=TravelPreferences(**preferences),
        tasks=[PlannerTask(task_type=task, description=task.value) for task in tasks],
        missing_information=list(missing),
        requires_clarification=clarify,
        clarification_question=question,
    )


@pytest.mark.parametrize(
    ("task", "preferences"),
    [
        (TaskTypes.RESEARCH_DESTINATION, {}),
        (TaskTypes.BUILD_ITINERARY, {"duration_days": 3}),
        (
            TaskTypes.SEARCH_FLIGHTS,
            {"origin": "Rome", "departure_date": "2030-01-10", "travelers": 1},
        ),
        (
            TaskTypes.SEARCH_HOTELS,
            {"departure_date": "2030-01-10", "duration_days": 4, "travelers": 2},
        ),
        (TaskTypes.VALIDATE_BUDGET, {"budget": "100.55", "currency": "EUR"}),
    ],
)
def test_ready_plan_clears_stale_clarification(task, preferences):
    plan = plan_for(
        task,
        destination="Lisbon",
        **preferences,
        missing=[" ", "destination", "destination"],
        clarify=True,
        question="Where do you want to go?",
    )
    result = validate_plan(plan)
    assert not result.requires_clarification
    assert result.missing_information == []
    assert result.clarification_question is None
    assert result.tasks == plan.tasks


@pytest.mark.parametrize(
    "question", [None, "", "  ", "?", "Please clarify?", "What is your budget?"]
)
def test_missing_destination_gets_a_specific_question(question):
    plan = plan_for(
        TaskTypes.RESEARCH_DESTINATION,
        missing=[" destination ", "", "destination"],
        question=question,
        clarify=True,
    )
    result = validate_plan(plan, user_text="Research my trip")
    assert result.requires_clarification
    assert result.missing_information == ["destination"]
    assert "destination" in result.clarification_question
    assert result.clarification_question.endswith("?")
    assert result.tasks == plan.tasks


def test_empty_request_is_not_ready_and_does_not_invent_tasks():
    result = validate_plan(plan_for())
    assert result.requires_clarification
    assert result.tasks == []
    assert result.missing_information == ["destination", "departure_date"]
    assert "destination" in result.clarification_question
    assert "departure date" in result.clarification_question


def test_missing_required_fields_override_incorrect_ready_flag():
    plan = plan_for(
        TaskTypes.SEARCH_FLIGHTS,
        TaskTypes.BUILD_ITINERARY,
        destination="Recife",
        travelers=2,
        duration_days=3,
        question="What is your budget?",
    )
    result = validate_plan(plan)
    assert result.requires_clarification
    assert result.missing_information == ["origin", "departure_date"]
    assert "departure city" in result.clarification_question
    assert "departure date" in result.clarification_question
    assert [task.task_type for task in result.tasks] == [
        TaskTypes.SEARCH_FLIGHTS,
        TaskTypes.BUILD_ITINERARY,
    ]
    assert result.tasks[1].dependencies == ["SEARCH_FLIGHTS"]
    assert plan.tasks[1].dependencies == []


@pytest.mark.parametrize(
    ("text", "question"),
    [
        ("Quero pesquisar uma viagem", "Qual é o seu destino?"),
        ("I want to travel", "Where do you want to go?"),
        ("Je veux voyager", "Où voulez-vous aller ?"),
        ("Ich plane eine Reise", "Wohin soll die Reise gehen?"),
    ],
)
def test_aligned_question_is_preserved_in_the_users_language(text, question):
    plan = plan_for(
        TaskTypes.RESEARCH_DESTINATION, missing=["destination"], question=question
    )
    result = validate_plan(plan, user_text=text)
    assert result.requires_clarification
    assert result.clarification_question == question


def test_portuguese_request_overrides_english_model_question():
    plan = plan_for(TaskTypes.RESEARCH_DESTINATION, question="Where are you going?")
    result = validate_plan(plan, user_text="Quero pesquisar uma viagem")
    assert "destino" in result.clarification_question


@pytest.mark.parametrize(("end_day", "duration"), [(15, 5), (10, 1)])
def test_consistent_dates_and_duration_are_ready(end_day, duration):
    plan = plan_for(
        TaskTypes.BUILD_ITINERARY,
        destination="Recife",
        departure_date=date(2030, 6, 10),
        return_date=date(2030, 6, end_day),
        duration_days=duration,
        question="How long is your trip?",
    )
    assert validate_plan(plan).clarification_question is None
    assert not validate_plan(plan).requires_clarification


@pytest.mark.parametrize(
    ("end_day", "duration", "fields", "topic"),
    [
        (9, 5, ["departure_date", "return_date"], "before departure"),
        (15, 20, ["duration_days"], "number of days"),
        (10, 2, ["duration_days"], "number of days"),
    ],
)
def test_conflicts_preserve_preferences_and_intent(end_day, duration, fields, topic):
    plan = plan_for(
        TaskTypes.BUILD_ITINERARY,
        destination="Recife",
        departure_date=date(2030, 6, 10),
        return_date=date(2030, 6, end_day),
        duration_days=duration,
        question="What is your budget?",
    )
    result = validate_plan(plan, user_text="Plan my trip")
    assert result.requires_clarification
    assert result.missing_information == fields
    assert topic in result.clarification_question
    assert "budget" not in result.clarification_question
    assert result.preferences == plan.preferences
    assert result.tasks == plan.tasks
    assert validate_plan(result) == result


def test_question_must_address_the_missing_date():
    plan = plan_for(
        TaskTypes.SEARCH_HOTELS,
        destination="Recife",
        travelers=2,
        departure_date=date(2030, 6, 10),
        missing=["dates"],
        question="What is your departure date?",
        clarify=True,
    )
    result = validate_plan(plan)
    assert result.missing_information == ["return_date"]
    assert "return date" in result.clarification_question
    assert "departure" not in result.clarification_question


def test_destination_research_does_not_require_travel_dates():
    plan = plan_for(
        TaskTypes.RESEARCH_DESTINATION,
        destination="Recife",
        missing=["departure_date", "return_date", "travelers"],
        clarify=True,
        question="Quando você vai viajar?",
    )
    result = validate_plan(plan)
    assert not result.requires_clarification
    assert result.missing_information == []
    assert result.clarification_question is None


def test_conflicting_dates_and_missing_details_are_both_addressed():
    plan = plan_for(
        TaskTypes.SEARCH_HOTELS,
        departure_date=date(2030, 6, 10),
        return_date=date(2030, 6, 9),
        travelers=1,
        missing=["return_date", "destination"],
        question="Qual é o destino?",
        clarify=True,
    )
    result = validate_plan(plan)
    assert result.missing_information == [
        "departure_date",
        "return_date",
        "destination",
    ]
    assert "ida e volta" in result.clarification_question
    assert "destino" in result.clarification_question
