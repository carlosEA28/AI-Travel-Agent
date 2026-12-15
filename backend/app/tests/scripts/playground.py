"""Interactive Planner playground. Each request uses the configured OpenAI model."""

from time import perf_counter

from langchain.messages import HumanMessage, SystemMessage
from langchain_core.exceptions import LangChainException
from openai import OpenAIError

from src.agents.planner.dependencies import resolve_plan_dependencies
from src.agents.planner.prompt import PlannerPrompts
from src.agents.planner.schemas import PlannerResponse


def run_planner(request: str) -> PlannerResponse:
    # Load settings only when the user submits a request.
    from src.llm.factory import get_llm

    # plannerAgent takes TravelPreferences. Use its template directly for raw text.
    messages = [
        SystemMessage(content=PlannerPrompts.PLANNER_SYSTEM_PROMPT),
        HumanMessage(content=PlannerPrompts.get_planner_prompt(user_request=request)),
    ]
    response = get_llm().with_structured_output(PlannerResponse).invoke(messages)
    if not isinstance(response, PlannerResponse):
        raise TypeError("Invalid planner response")
    return resolve_plan_dependencies(response)


def read_request() -> str:
    line = input("You: ").strip()
    lines = [line]
    while line.endswith(","):
        line = input().strip()
        if line.casefold() == "exit":
            return "exit"
        lines.append(line)
    return "\n".join(lines).strip()


def main() -> None:
    print("AI Travel Agent — Planner Playground")
    print("Type 'exit' to quit.\n")

    try:
        while True:
            request = read_request()
            if request.casefold() == "exit":
                break
            if not request:
                continue

            start = perf_counter()
            try:
                response = run_planner(request)
            except (OpenAIError, LangChainException, ValueError, TypeError) as exc:
                # Provider errors can contain credentials or other sensitive data.
                output = f"Planner error: {type(exc).__name__}"
            else:
                output = f"Planner response:\n\n{response.model_dump_json(indent=2)}"
            elapsed = perf_counter() - start
            print(f"\n{output}\n\nExecution time: {elapsed:.2f}s\n")
    except EOFError, KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
