from src.agents.planner.agent import planner_agent
from src.agents.planner.schemas import PlannerResponse
from src.workflows.state import TravelState, TravelStatus
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage


async def planner_node(state: TravelState) -> dict[str, PlannerResponse | TravelStatus]:
    """Plan the latest user turn without modifying the conversation."""
    messages = state.get("messages", [])
    for index in reversed(range(len(messages))):
        current = messages[index]
        if isinstance(current, HumanMessage):
            break
    else:
        raise ValueError("Planning requires a non-empty user message.")

    user_text = current.text
    if not user_text.strip():
        raise ValueError("Planning requires a non-empty user message.")

    # Tool calls and their results belong to execution, not conversation history.
    history = [
        msg
        for msg in messages[:index]
        if isinstance(msg, HumanMessage)
        or (isinstance(msg, AIMessage) and not msg.tool_calls)
    ]
    response = await planner_agent(
        user_text=user_text,
        previous_plan=state.get("planner_response"),
        history=history,
    )
    return {"planner_response": response, "status": TravelStatus.PLANNING}


def clarification_node(
    state: TravelState,
) -> dict[str, list[AIMessage] | TravelStatus]:

    response = state.get("planner_response")

    if not response or not response.requires_clarification:
        raise ValueError("No planner response found")

    if response.requires_clarification != True:
        raise ValueError("Requires Clarification field has to be true")

    if response.clarification_question is None or response.clarification_question == "":
        raise ValueError("Response field is required")

    ai_msg = AIMessage(content=response.clarification_question)

    return {
        "messages": [ai_msg],
        "status": TravelStatus.AWAITING_CLARIFICATION,
    }


def plan_ready_node(state: TravelState) -> dict[str, TravelStatus]:
    response = state.get("planner_response")

    if not response:
        raise ValueError("No planner response found")

    if response.requires_clarification:
        raise ValueError("Requires Clarification field has to be false")

    if not response.tasks:
        raise ValueError("No tasks were found")

    return {"status": TravelStatus.PLAN_READY}
