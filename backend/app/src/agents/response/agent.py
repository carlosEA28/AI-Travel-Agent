from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.planner.schemas import PlannerResponse
from src.agents.response.prompt import ResponsePrompts
from src.llm.factory import get_llm


async def response_agent(
    user_message: str,
    planner_response: PlannerResponse,
    previous_plan: PlannerResponse | None = None,
) -> str:
    messages = [
        SystemMessage(content=ResponsePrompts.RESPONSE_SYSTEM_PROMPT),
        HumanMessage(
            content=ResponsePrompts.get_response_prompt(
                user_message=user_message,
                planner_response=planner_response,
                previous_plan=previous_plan,
            )
        ),
    ]

    model = get_llm(max_retries=3)

    response = await model.ainvoke(messages)

    text = response.content
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Response agent returned empty or invalid content")

    return text
