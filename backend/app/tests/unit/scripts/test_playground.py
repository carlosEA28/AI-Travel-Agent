from unittest.mock import AsyncMock

import pytest
from langchain_core.exceptions import LangChainException
from langchain_core.messages import AIMessage
from openai import OpenAIError


@pytest.fixture
def session(monkeypatch, mocker):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    from scripts import playground

    graph = AsyncMock()
    mocker.patch.object(playground, "build_travel_graph", return_value=graph)
    return playground, graph


async def reply(state, config):
    return {"messages": [*state["messages"], AIMessage("Quando?")]}


def test_playground_keeps_turns_in_one_thread(session, mocker, capsys):
    playground, graph = session
    graph.ainvoke.side_effect = reply
    mocker.patch(
        "builtins.input",
        side_effect=["", "Quero ir a Recife,", "somos dois.", "Só hotel.", "exit"],
    )
    playground.main()
    first, second = graph.ainvoke.await_args_list
    a, b = (call.args[0]["messages"][0] for call in (first, second))
    assert a.text == "Quero ir a Recife,\nsomos dois."
    assert b.text == "Só hotel."
    assert a.id and b.id and a.id != b.id
    assert first.kwargs["config"]["configurable"]["thread_id"]
    assert first.kwargs["config"] == second.kwargs["config"]
    assert capsys.readouterr().out.count("Assistant: Quando?") == 2


@pytest.mark.parametrize(
    "error_type", [OpenAIError, LangChainException, ValueError, TypeError]
)
def test_error_is_redacted_and_next_turn_still_runs(
    session, mocker, capsys, error_type
):
    playground, graph = session

    async def fail_once(state, config):
        if state["messages"][0].text == "Paris":
            raise error_type("sensitive details")
        return await reply(state, config)

    graph.ainvoke.side_effect = fail_once
    mocker.patch("builtins.input", side_effect=["Paris", "Recife", "exit"])
    mocker.patch.object(playground, "perf_counter", side_effect=[1, 1.25, 3, 4.5])
    playground.main()
    output = capsys.readouterr().out
    assert "sensitive details" not in output
    assert f"Workflow error: {error_type.__name__}\n\nExecution time: 0.25s" in output
    assert "Assistant: Quando?\n\nExecution time: 1.50s" in output
    assert graph.ainvoke.await_count == 2
