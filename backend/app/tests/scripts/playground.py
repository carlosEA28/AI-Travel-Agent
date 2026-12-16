"""Interactive Travel Agent workflow playground."""

import asyncio
from time import perf_counter

from langchain_core.exceptions import LangChainException
from langchain_core.messages import HumanMessage
from openai import OpenAIError

from src.workflows.graph import build_travel_graph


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
    print("AI Travel Agent — LangGraph Playground")
    print("Type 'exit' to quit.\n")

    graph = build_travel_graph()

    try:
        while True:
            request = read_request()

            if request.casefold() == "exit":
                break

            if not request:
                continue

            start = perf_counter()

            try:
                result = await graph.ainvoke(
                    {
                        "messages": [HumanMessage(content=request)],
                    }
                )

                response = result.get("planner_response")
                status = result.get("status")
                messages = result.get("messages", [])

                print("\n" + "=" * 60)
                print("WORKFLOW RESULT")
                print("=" * 60)

                print(f"\nStatus: {status}")
                print(f"Messages count: {len(messages)}")

                print("\nCONVERSATION")
                print("-" * 60)

                for message in messages:
                    print(f"[{message.type.upper()}]: {message.text}")

                if response is not None:
                    print("\nPLANNER RESPONSE")
                    print("-" * 60)
                    print(response.model_dump_json(indent=2))

                    print("\nROUTING")
                    print("-" * 60)
                    print(
                        f"Requires clarification: " f"{response.requires_clarification}"
                    )
                    print(f"Tasks count: {len(response.tasks)}")

                    print("\nTASK DEPENDENCIES")
                    print("-" * 60)

                    for task in response.tasks:
                        dependencies = [str(dep) for dep in task.dependencies]

                        print(f"{task.task_type}: " f"{dependencies or 'Independent'}")

            except (OpenAIError, LangChainException, ValueError, TypeError) as exc:
                print(f"\nWorkflow error: {type(exc).__name__}")

            elapsed = perf_counter() - start

            print(f"\nExecution time: {elapsed:.2f}s")
            print("=" * 60 + "\n")

    except (EOFError, KeyboardInterrupt):
        print()


def main() -> None:
    asyncio.run(_main())


if __name__ == "__main__":
    main()
