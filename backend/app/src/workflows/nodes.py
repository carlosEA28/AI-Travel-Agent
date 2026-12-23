from langchain_core.messages import AIMessage, HumanMessage

from src.agents.planner.agent import planner_agent
from src.agents.planner.schemas import PlannerResponse
from src.agents.response.agent import response_agent
from src.workflows.state import TravelState, TravelStatus


async def planner_node(
    state: TravelState,
) -> dict[str, PlannerResponse | TravelStatus | None]:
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

    return {
        "previous_plan": state.get("planner_response"),
        "planner_response": response,
        "status": TravelStatus.PLANNING,
    }


def clarification_node(
    state: TravelState,
) -> dict[str, list[AIMessage] | TravelStatus]:

    response = state.get("planner_response")

    if not response or not response.requires_clarification:
        raise ValueError("No planner response found")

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


async def response_node(state: TravelState) -> dict[str, list[AIMessage]]:
    """Reply to the latest user turn while keeping the plan ready for execution."""
    response = state.get("planner_response")
    if response is None:
        raise ValueError("No planner response found")

    if state.get("status") != TravelStatus.PLAN_READY:
        raise ValueError("Response requires PLAN_READY status")

    messages = state.get("messages", [])
    user_message = next(
        (msg for msg in reversed(messages) if isinstance(msg, HumanMessage)), None
    )
    if user_message is None or not user_message.text.strip():
        raise ValueError("Response requires a non-empty user message.")

    text = await response_agent(
        user_message=user_message.text,
        planner_response=response,
        previous_plan=state.get("previous_plan"),
    )
    return {"messages": [AIMessage(content=text)]}
