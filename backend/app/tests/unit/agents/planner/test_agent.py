import importlib
import sys
from unittest.mock import AsyncMock

import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from src.agents.planner.prompt import PlannerPrompts
from src.agents.planner.schemas import PlannerResponse, PlannerTurn, TravelPreferences

pytestmark = pytest.mark.asyncio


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
    model = agent.get_llm.return_value.with_structured_output.return_value
    model.ainvoke = AsyncMock()
    return model


def as_turn(plan):
    return PlannerTurn(
        **plan.model_dump(), new_trip=False, replace_tasks=False, clear_fields=[]
    )


@pytest.fixture
def plan():
    return PlannerResponse(
        preferences=TravelPreferences(destination="Recife"),
        tasks=[],
        missing_information=[],
        requires_clarification=False,
    )


async def test_single_call_validates_original_text(
    agent, structured_model, plan, mocker
):
    request = "  Quero viajar para Recife.\nSomos dois.  "
    structured_model.ainvoke.return_value = as_turn(plan)
    validate = mocker.spy(agent, "validate_plan")

    result = await agent.planner_agent(request)

    agent.get_llm.assert_called_once_with(max_retries=3)
    agent.get_llm.return_value.with_structured_output.assert_called_once_with(
        PlannerTurn
    )
    structured_model.ainvoke.assert_awaited_once_with(
        [
            SystemMessage(content=PlannerPrompts.PLANNER_SYSTEM_PROMPT),
            HumanMessage(
                content=PlannerPrompts.get_planner_prompt(user_request=request)
            ),
        ]
    )
    validate.assert_called_once_with(plan, user_text=request)
    assert isinstance(result, PlannerResponse)
    assert result is validate.spy_return


@pytest.mark.parametrize(
    "with_plan,with_history", [(True, False), (False, True), (True, True)]
)
async def test_optional_context(agent, structured_model, plan, with_plan, with_history):
    history = [HumanMessage(content="Vou a Recife"), AIMessage(content="Quando?")]
    request = "Na verdade, vou a Salvador."
    updated = plan.model_copy(
        update={"preferences": TravelPreferences(destination="Salvador")}
    )
    structured_model.ainvoke.return_value = as_turn(updated)

    result = await agent.planner_agent(
        request,
        previous_plan=plan if with_plan else None,
        history=history if with_history else None,
    )

    structured_model.ainvoke.assert_awaited_once()
    messages = structured_model.ainvoke.await_args.args[0]
    assert messages[1:-1] == (history if with_history else [])
    assert messages[-1].text.count(request) == 1
    assert (plan.model_dump_json() in messages[-1].text) == with_plan
    assert result.preferences.destination == "Salvador"


async def test_propagates_failure_without_retry(agent, structured_model):
    error = RuntimeError("provider failed")
    structured_model.ainvoke.side_effect = error
    with pytest.raises(RuntimeError) as exc:
        await agent.planner_agent("Quero viajar")
    assert exc.value is error
    structured_model.ainvoke.assert_awaited_once()


async def test_invalid_response_raises(agent, structured_model):
    structured_model.ainvoke.return_value = None
    with pytest.raises(TypeError, match="Invalid structured Planner response"):
        await agent.planner_agent("Quero viajar")
    structured_model.ainvoke.assert_awaited_once()


@pytest.mark.parametrize(
    ("message", "changes"),
    [
        ("Inclua um roteiro.", {}),
        (
            "Agora somos três e vamos para Salvador.",
            {"travelers": 3, "destination": "Salvador"},
        ),
    ],
)
async def test_validation_keeps_updated_preferences(
    agent, structured_model, plan, message, changes
):
    previous = TravelPreferences(
        origin="São Paulo",
        destination="Recife",
        travelers=2,
        budget=6000,
        currency="BRL",
    )
    plan.preferences = previous.model_copy(deep=True)
    updated = previous.model_copy(update=changes)
    structured_model.ainvoke.return_value = as_turn(
        plan.model_copy(update={"preferences": TravelPreferences(**changes)})
    )

    result = await agent.planner_agent(message, previous_plan=plan)

    assert result.preferences == updated
    assert plan.preferences == previous
    structured_model.ainvoke.assert_awaited_once()
    assert (
        plan.model_dump_json() in structured_model.ainvoke.await_args.args[0][-1].text
    )
