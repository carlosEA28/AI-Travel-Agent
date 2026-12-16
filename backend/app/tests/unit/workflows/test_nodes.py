import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

from src.agents.planner.schemas import PlannerResponse, TravelPreferences
from src.workflows.state import TravelStatus

pytestmark = pytest.mark.asyncio


@pytest.fixture
def nodes(monkeypatch, mocker):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    from src.workflows import nodes

    mocker.patch.object(nodes, "planner_agent", autospec=True)
    return nodes


async def test_first_turn_returns_only_planning_update(nodes):
    original = "  Quero viajar,\nsaindo de São Paulo.  "
    state = {"messages": [HumanMessage(original)]}
    update = await nodes.planner_node(state)

    nodes.planner_agent.assert_awaited_once_with(
        user_text=original, previous_plan=None, history=[]
    )
    assert update == {
        "planner_response": nodes.planner_agent.return_value,
        "status": TravelStatus.PLANNING,
    }


async def test_follow_up_keeps_only_prior_conversation_and_preserves_state(nodes):
    previous = PlannerResponse(
        preferences=TravelPreferences(destination="Recife"),
        tasks=[],
        missing_information=["travelers"],
        requires_clarification=True,
        clarification_question="Quantas pessoas?",
    )
    request = HumanMessage("Quero ir a Recife")
    question = AIMessage("Quantas pessoas?")
    messages = [
        SystemMessage("Instruções internas"),
        request,
        AIMessage(content="", tool_calls=[{"id": "1", "name": "lookup", "args": {}}]),
        ToolMessage(content="Resultado", tool_call_id="1"),
        question,
        HumanMessage("  Somos dois.  "),
        AIMessage("Processando"),
    ]
    state = {"messages": messages.copy(), "planner_response": previous}
    await nodes.planner_node(state)

    nodes.planner_agent.assert_awaited_once_with(
        user_text="  Somos dois.  ", previous_plan=previous, history=[request, question]
    )
    assert state == {"messages": messages, "planner_response": previous}


@pytest.mark.parametrize(
    "messages", [[], [AIMessage("Olá")], [HumanMessage("Recife"), HumanMessage("  ")]]
)
async def test_invalid_turn_skips_planner(nodes, messages):
    with pytest.raises(ValueError, match="non-empty user message"):
        await nodes.planner_node({"messages": messages})
    nodes.planner_agent.assert_not_called()


async def test_planner_failure_propagates_without_retry(nodes):
    nodes.planner_agent.side_effect = RuntimeError("provider failed")
    with pytest.raises(RuntimeError, match="provider failed"):
        await nodes.planner_node({"messages": [HumanMessage("Quero viajar")]})
    nodes.planner_agent.assert_awaited_once()
