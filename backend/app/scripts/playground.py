"""Interactive Travel Agent workflow playground."""

import asyncio
import json
from time import perf_counter
from uuid import uuid4

from langchain_core.exceptions import LangChainException
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from openai import OpenAIError

from src.workflows.graph import build_travel_graph
from src.workflows.state import TravelState, TravelStatus

HELP = """
End a line with a comma to continue typing.
/new                 Start an independent conversation
/history             Show this conversation's messages
/state               Show the current workflow state as JSON
/thread              Show the active thread ID
/threads             List sessions (* marks the active one)
/switch <thread_id>  Return to an existing session
/help                Show this help
/exit or exit        Quit and discard all sessions
"""


def read_request() -> str:
    """Read a multiline request, allowing commands to cancel unfinished input."""
    lines: list[str] = []
    while True:
        line = input("You: " if not lines else "... ").strip()
        if line.startswith("/") or line.casefold() == "exit":
            return line
        lines.append(line)
        if not line.endswith(","):
            return "\n".join(lines).strip()


def thread_config(thread_id: str) -> RunnableConfig:
    """Select a conversation without pinning a specific checkpoint."""
    return {"configurable": {"thread_id": thread_id}}


def show_result(state: TravelState) -> None:
    """Show the current decision and task dependencies."""
    status = state.get("status")
    print(f"\nStatus: {status}")
    response = state.get("planner_response")
    if response is None:
        return
    if status == TravelStatus.AWAITING_CLARIFICATION:
        print(f"\nAssistant: {response.clarification_question}")
    elif status == TravelStatus.PLAN_READY:
        print("\nPlan ready. No travel tasks have been executed.")
    print("\nPLANNER RESPONSE")
    print(response.model_dump_json(indent=2))
    print(f"\nTASK DEPENDENCIES ({len(response.tasks)} tasks)")
    for task in response.tasks:
        print(f"{task.task_type}: {', '.join(task.dependencies) or 'Independent'}")


def show_checkpoint(state: TravelState, command: str) -> None:
    """Display only conversational messages and public planning fields."""
    if not state.get("messages"):
        print("No messages yet.")
        return
    messages = [
        {
            "role": "Human" if isinstance(msg, HumanMessage) else "Assistant",
            "text": msg.text,
        }
        for msg in state["messages"]
        if isinstance(msg, (HumanMessage, AIMessage))
    ]
    if command == "/history":
        for message in messages:
            print(f"{message['role']}: {message['text']}")
        return
    response = state.get("planner_response")
    print(
        json.dumps(
            {
                "status": state.get("status"),
                "planner_response": response.model_dump(mode="json")
                if response
                else None,
                "messages": messages,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


async def handle_command(
    request: str, graph: CompiledStateGraph, threads: list[str], active: str
) -> str:
    """Handle a local command and return the selected thread ID."""
    parts = request.split(maxsplit=1)
    command = parts[0].casefold()
    if command == "/switch":
        if len(parts) != 2 or parts[1] not in threads:
            print(
                "Unknown or missing thread ID. Use /threads, then /switch <thread_id>."
            )
            return active
        snapshot = await graph.aget_state(thread_config(parts[1]))
        active = parts[1]
        print(f"Active thread: {active}")
        print(f"Status: {snapshot.values.get('status', 'empty')}")
    elif len(parts) > 1:
        print("Unexpected arguments. Use /help for commands.")
    elif command == "/new":
        active = str(uuid4())
        threads.append(active)
        print(f"Active thread: {active}")
    elif command == "/thread":
        print(f"Active thread: {active}")
    elif command == "/threads":
        for thread in threads:
            print(f"{'*' if thread == active else ' '} {thread}")
    elif command in {"/history", "/state"}:
        snapshot = await graph.aget_state(thread_config(active))
        show_checkpoint(snapshot.values, command)
    elif command == "/help":
        print(HELP)
    else:
        print("Unknown command. Use /help for commands.")
    return active


async def _main() -> None:
    print("AI Travel Agent — LangGraph Playground")
    print("Conversations are stored in memory and lost when this process exits.")
    print(HELP)
    graph = build_travel_graph()
    active = str(uuid4())
    threads = [active]
    print(f"Active thread: {active}")

    while True:
        request = read_request()
        if request.casefold() in {"exit", "/exit"}:
            return
        if not request:
            continue

        start = perf_counter()
        try:
            if request.startswith("/"):
                active = await handle_command(request, graph, threads, active)
                continue
            result = await graph.ainvoke(
                {"messages": [HumanMessage(content=request)]},
                config=thread_config(active),
            )
            show_result(result)
        except (OpenAIError, LangChainException, ValueError, TypeError) as exc:
            print(f"\nWorkflow error: {type(exc).__name__}")
        if not request.startswith("/"):
            print(f"\nExecution time: {perf_counter() - start:.2f}s")
            print("=" * 60 + "\n")


def main() -> None:
    """Run the terminal session until exit or interruption."""
    try:
        asyncio.run(_main())
    except EOFError, KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
