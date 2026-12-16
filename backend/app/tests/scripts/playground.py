"""Interactive Planner playground. Each request uses the configured OpenAI model."""

import asyncio
from time import perf_counter

from langchain_core.exceptions import LangChainException
from openai import OpenAIError


def read_request() -> str:
    line = input("You: ").strip()
    lines = [line]
    while line.endswith(","):
        line = input().strip()
        if line.casefold() == "exit":
            return "exit"
        lines.append(line)
    return "\n".join(lines).strip()


async def _main() -> None:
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
                from src.agents.planner.agent import planner_agent

                response = await planner_agent(request)
            except (OpenAIError, LangChainException, ValueError, TypeError) as exc:
                # Provider errors can contain credentials or other sensitive data.
                output = f"Planner error: {type(exc).__name__}"
            else:
                output = f"Planner response:\n\n{response.model_dump_json(indent=2)}"
            elapsed = perf_counter() - start
            print(f"\n{output}\n\nExecution time: {elapsed:.2f}s\n")
    except EOFError, KeyboardInterrupt:
        print()


def main() -> None:
    asyncio.run(_main())


if __name__ == "__main__":
    main()
