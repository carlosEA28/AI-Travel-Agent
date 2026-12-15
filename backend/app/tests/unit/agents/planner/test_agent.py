import importlib
import sys
from datetime import date
from decimal import Decimal

import pytest
from langchain.messages import HumanMessage, SystemMessage
from pydantic import ValidationError

from src.agents.planner.prompt import PlannerPrompts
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


@pytest.fixture
def agent(monkeypatch, mocker):
    # Settings are loaded when the agent imports the factory.
    existing_modules = set(sys.modules)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    module = importlib.import_module("src.agents.planner.agent")
    mocker.patch.object(module, "get_llm", autospec=True)
    yield module
    for name in ("src.agents.planner.agent", "src.llm.factory", "src.core.config"):
        if name not in existing_modules:
            sys.modules.pop(name, None)


@pytest.fixture
def structured_model(agent):
    # plannerAgent uses the synchronous LangChain invoke interface.
    return agent.get_llm.return_value.with_structured_output.return_value


def test_planner_invokes_structured_model_with_request_and_context(
    agent, structured_model
):
    accommodation = AccommodationPreferences(
        type=AccommodationType.HOTEL,
        star_ratings=[4, 5],
        location_preference="Boa Viagem",
        breakfast_included=False,
        amenities=["Wi-Fi", "piscina"],
    )
    state = TravelPreferences(
        origin="São Paulo",
        destination="Recife",
        departure_date=date(2030, 6, 10),
        return_date=date(2030, 6, 15),
        duration_days=5,
        travelers=2,
        budget=Decimal("4500.75"),
        budget_scope=BudgetScope.FLIGHTS,
        currency="BRL",
        interests=["praias", "história"],
        accommodation=accommodation,
        travel_purpose=TravelPurpose.LEISURE,
        travel_pace=TravelPace.RELAXED,
    )
    plan = PlannerResponse(
        preferences=state,
        tasks=[
            PlannerTask(
                task_type=TaskTypes.SEARCH_FLIGHTS,
                description="Buscar voos para Recife",
                dependencies=[],
            )
        ],
        missing_information=[],
        requires_clarification=False,
    )
    structured_model.invoke.return_value = plan

    result = agent.plannerAgent(state)

    agent.get_llm.assert_called_once_with()
    agent.get_llm.return_value.with_structured_output.assert_called_once_with(
        PlannerResponse
    )
    expected_prompt = PlannerPrompts.get_planner_prompt(
        user_request=(
            "Origin: São Paulo. Destination: Recife. Departure date: 2030-06-10. "
            "Return date: 2030-06-15. Duration: 5 days. Travelers: 2. "
            "Budget: 4500.75 BRL. Budget scope: FLIGHTS. Interests: praias, história. "
            f"Accommodation: {accommodation.model_dump_json()}. "
            "Travel purpose: LEISURE. Travel pace: RELAXED."
        ),
        context=(
            "Origin: São Paulo; Destination: Recife; Dates: 2030-06-10 to 2030-06-15; "
            "Travelers: 2; Budget: 4500.75 BRL; Budget scope: FLIGHTS; "
            "Interests: praias, história."
        ),
    )
    structured_model.invoke.assert_called_once_with(
        [
            SystemMessage(content=PlannerPrompts.PLANNER_SYSTEM_PROMPT),
            HumanMessage(content=expected_prompt),
        ]
    )
    assert result == {"Planner": plan}


def test_planner_rebuilds_dependencies_after_structured_output(agent, structured_model):
    state = TravelPreferences(
        departure_date=date(2030, 6, 10),
        duration_days=5,
        travelers=2,
        budget=Decimal("4500.75"),
        currency="BRL",
    )
    budget = PlannerTask(
        task_type=TaskTypes.VALIDATE_BUDGET,
        description="Check costs",
        dependencies=["UNKNOWN"],
    )
    hotels = PlannerTask(
        task_type=TaskTypes.SEARCH_HOTELS,
        description="Find hotels",
        dependencies=["VALIDATE_BUDGET"],
    )
    plan = PlannerResponse(
        preferences=state,
        tasks=[budget, hotels, hotels],
        missing_information=["destination"],
        requires_clarification=True,
        clarification_question="Para onde você vai?",
    )
    structured_model.invoke.return_value = plan

    result = agent.plannerAgent(state)["Planner"]

    assert result.tasks == [
        hotels.model_copy(update={"dependencies": []}),
        budget.model_copy(update={"dependencies": ["SEARCH_HOTELS"]}),
    ]
    assert result.model_dump(exclude={"tasks"}) == plan.model_dump(exclude={"tasks"})
    assert plan.tasks == [budget, hotels, hotels]


def test_planner_marks_unknown_preferences_and_returns_clarification(
    agent, structured_model
):
    state = TravelPreferences(destination="Recife", interests=[])
    plan = PlannerResponse(
        preferences=state,
        tasks=[],
        missing_information=["departure_date", "return_date"],
        requires_clarification=True,
        clarification_question="Quando você vai e volta?",
    )
    structured_model.invoke.return_value = plan

    assert agent.plannerAgent(state) == {"Planner": plan}

    structured_model.invoke.assert_called_once()
    system, human = structured_model.invoke.call_args.args[0]
    assert system.content == PlannerPrompts.PLANNER_SYSTEM_PROMPT
    assert "Origin: not informed. Destination: Recife." in human.content
    assert "Departure date: not informed. Return date: not informed." in human.content
    assert "Dates: not informed to not informed" in human.content
    assert "Travelers: not informed" in human.content
    assert "Budget: not informed" in human.content
    assert "Budget scope: null" in human.content
    assert "Interests: not informed" in human.content
    assert (
        "Accommodation: null. Travel purpose: null. Travel pace: null." in human.content
    )


def test_factory_error_propagates(agent):
    error = RuntimeError("Model unavailable")
    agent.get_llm.side_effect = error

    with pytest.raises(RuntimeError) as exc:
        agent.plannerAgent(TravelPreferences(interests=[]))

    assert exc.value is error


@pytest.mark.parametrize("stage", ["configuration", "invocation"])
def test_model_errors_are_logged_and_return_no_plan(
    agent, structured_model, caplog, stage
):
    error = RuntimeError("Model failure")
    if stage == "configuration":
        agent.get_llm.return_value.with_structured_output.side_effect = error
    else:
        structured_model.invoke.side_effect = error

    assert agent.plannerAgent(TravelPreferences(interests=[])) == {"Planner": None}
    assert any(
        record.exc_info and record.exc_info[1] is error for record in caplog.records
    )


def test_structured_output_validation_failure_returns_no_plan(
    agent, structured_model, caplog
):
    def parse_invalid_response(messages):
        return PlannerResponse.model_validate({"tasks": []})

    structured_model.invoke.side_effect = parse_invalid_response

    assert agent.plannerAgent(TravelPreferences(interests=[])) == {"Planner": None}
    structured_model.invoke.assert_called_once()
    assert "Malformed structured Planner response" in caplog.text
    assert any(
        record.exc_info and isinstance(record.exc_info[1], ValidationError)
        for record in caplog.records
    )


@pytest.mark.parametrize("invalid_response", [None, {"tasks": []}, "invalid"])
def test_unparsed_responses_are_rejected(
    agent, structured_model, caplog, invalid_response
):
    structured_model.invoke.return_value = invalid_response

    assert agent.plannerAgent(TravelPreferences(interests=[])) == {"Planner": None}
    assert any(
        record.exc_info and isinstance(record.exc_info[1], TypeError)
        for record in caplog.records
    )


@pytest.mark.parametrize("end_day", [9, 15])
def test_agent_preserves_user_conflicts_even_if_model_changes_dates(
    agent, structured_model, end_day
):
    state = TravelPreferences(
        destination="Recife",
        departure_date=date(2030, 6, 10),
        return_date=date(2030, 6, end_day),
        duration_days=20,
        interests=["Quero um roteiro de viagem"],
    )
    structured_model.invoke.return_value = PlannerResponse(
        preferences=state.model_copy(update={"return_date": date(2030, 6, 30)}),
        tasks=[
            PlannerTask(
                task_type=TaskTypes.BUILD_ITINERARY, description="Montar roteiro"
            )
        ],
        missing_information=[],
        requires_clarification=False,
    )
    result = agent.plannerAgent(state)["Planner"]
    structured_model.invoke.assert_called_once()
    assert result.preferences == state
    assert result.requires_clarification
    assert "datas" in result.clarification_question
    assert result.tasks[0].task_type is TaskTypes.BUILD_ITINERARY
