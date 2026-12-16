import pytest
from langchain_core.exceptions import LangChainException
from openai import OpenAIError

from src.agents.planner.schemas import PlannerResponse, TravelPreferences
from tests.scripts import playground


@pytest.fixture
def agent(monkeypatch, mocker):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    plan = PlannerResponse(
        preferences=TravelPreferences(destination="Recife"),
        tasks=[],
        missing_information=[],
        requires_clarification=False,
    )
    return mocker.patch(
        "src.agents.planner.agent.planner_agent", autospec=True, return_value=plan
    )


def test_playground_delegates_each_request_to_agent(agent, mocker, capsys):
    mocker.patch(
        "builtins.input",
        side_effect=["", "Quero ir a Recife,", "somos dois.", "Só hotel.", "exit"],
    )

    playground.main()

    assert agent.await_args_list == [
        mocker.call("Quero ir a Recife,\nsomos dois."),
        mocker.call("Só hotel."),
    ]
    assert (
        capsys.readouterr().out.count(agent.return_value.model_dump_json(indent=2)) == 2
    )


@pytest.mark.parametrize(
    "error_type", [OpenAIError, LangChainException, ValueError, TypeError]
)
def test_error_is_redacted_and_next_turn_still_runs(agent, mocker, capsys, error_type):
    plan = agent.return_value
    agent.side_effect = [error_type("sensitive details"), plan]
    mocker.patch("builtins.input", side_effect=["Paris", "Recife", "exit"])
    mocker.patch.object(playground, "perf_counter", side_effect=[1, 1.25, 3, 4.5])

    playground.main()

    output = capsys.readouterr().out
    assert "sensitive details" not in output
    assert f"Planner error: {error_type.__name__}\n\nExecution time: 0.25s" in output
    assert f"{plan.model_dump_json(indent=2)}\n\nExecution time: 1.50s" in output
    assert agent.await_args_list == [mocker.call("Paris"), mocker.call("Recife")]
