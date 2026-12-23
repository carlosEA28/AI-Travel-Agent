"""Interactive Travel Agent workflow playground."""

import asyncio
import json
import re
from time import perf_counter
from uuid import uuid4

from langchain_core.exceptions import LangChainException
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from openai import OpenAIError

from src.core.config import settings
from src.workflows.graph import build_travel_graph
from src.workflows.state import TravelState

RECOVERABLE_ERRORS = (
    OpenAIError,
    LangChainException,
    ValueError,
    TypeError,
    LookupError,
    RuntimeError,
    OSError,
    AttributeError,
)

HELP = """
End a line with a comma to continue typing.
/debug               Toggle workflow details after each turn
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


def redact(text: str) -> str:
    """Mask the configured key and common credentials in displayed text."""
    key = settings.openai_api_key.get_secret_value()
    text = text.replace(key, "[REDACTED]")
    return re.sub(
        r"(?i)\b(?:sk-[\w-]+|bearer\s+[^\s\",]+|(?:api[_-]?key|password|token)\s*[:=]\s*[^\s\",]+)",
        "[REDACTED]",
        text,
    )


def show_reply(state: TravelState, turn: HumanMessage) -> None:
    """Display only the last conversational reply following this turn's ID."""
    reply: str | None = None
    for message in reversed(state.get("messages", [])):
        if isinstance(message, HumanMessage):
            if message.id == turn.id and reply:
                print(f"\nAssistant: {redact(reply)}")
                return
            break
        if isinstance(message, AIMessage) and not message.tool_calls and reply is None:
            reply = message.text.strip()
    print("\nNo assistant response received for this turn.")


def show_debug(state: TravelState, active: str) -> None:
    """Print planning details for the active thread."""
    print(f"\nThread ID: {active}")
    print(f"Status: {state.get('status', 'unknown')}")
    print(f"Total messages: {len(state.get('messages', []))}")
    response = state.get("planner_response")
    previous = state.get("previous_plan")
    print("Current PlannerResponse:")
    print(redact(response.model_dump_json(indent=2)) if response else "null")
    if previous:
        print("Previous PlannerResponse:")
        print(redact(previous.model_dump_json(indent=2)))
    missing = response.missing_information if response else []
    tasks = response.tasks if response else []
    print("Missing information:", redact(", ".join(missing)) or "None")
    print("Selected tasks:", ", ".join(task.task_type for task in tasks) or "None")
    print("Task dependencies:" if tasks else "Task dependencies: None")
    for task in tasks:
        dependencies = redact(", ".join(task.dependencies)) or "Independent"
        print(f"  {task.task_type}: {dependencies}")


def show_checkpoint(state: TravelState, command: str) -> None:
    """Display only conversational messages and public planning fields."""
    if command == "/history" and not state.get("messages"):
        print("No messages yet.")
        return
    messages = [
        {
            "role": "Human" if isinstance(msg, HumanMessage) else "Assistant",
            "text": redact(msg.text),
        }
        for msg in state.get("messages", [])
        if isinstance(msg, HumanMessage)
        or (isinstance(msg, AIMessage) and not msg.tool_calls)
    ]
    if command == "/history":
        for message in messages:
            print(f"{message['role']}: {message['text']}")
        return
    response = state.get("planner_response")
    previous = state.get("previous_plan")
    fields = {
        "status": state.get("status"),
        "messages": messages,
        "planner_response": response.model_dump(mode="json") if response else None,
        "previous_plan": previous.model_dump(mode="json") if previous else None,
    }
    print(redact(json.dumps(fields, indent=2, ensure_ascii=False)))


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
        state = snapshot.values if snapshot else None
        print(f"Status: {state.get('status', 'empty') if state else 'empty'}")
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
        if snapshot and snapshot.values:
            show_checkpoint(snapshot.values, command)
        else:
            print("No checkpoint yet.")
    elif command == "/help":
        print(HELP)
    else:
        print("Unknown command. Use /help for commands.")
    return active


async def _main() -> None:
    """Run local commands and submit one user message per turn."""
    print("AI Travel Agent — Conversational Playground\n")
    graph = build_travel_graph()
    active = str(uuid4())
    threads = [active]
    debug = False

    while True:
        try:
            request = read_request()
            if request.casefold() in {"exit", "/exit"}:
                return
            if not request:
                continue
            if request.casefold() == "/debug":
                debug = not debug
                print(f"Debug mode: {'on' if debug else 'off'}")
            elif request.startswith("/"):
                active = await handle_command(request, graph, threads, active)
            else:
                await run_turn(graph, active, request, debug)
        except RECOVERABLE_ERRORS as exc:
            # Checkpoint and provider exceptions may contain private request data.
            print(f"\nPlayground error: {type(exc).__name__}")


async def run_turn(
    graph: CompiledStateGraph, active: str, request: str, debug: bool
) -> None:
    """Submit one turn and report elapsed time."""
    turn = HumanMessage(content=request, id=str(uuid4()))
    start = perf_counter()
    try:
        result = await graph.ainvoke({"messages": [turn]}, config=thread_config(active))
    except RECOVERABLE_ERRORS as exc:
        print(f"\nWorkflow error: {type(exc).__name__}")
    else:
        if result:
            show_reply(result, turn)
            if debug:
                show_debug(result, active)
        else:
            print("\nNo workflow result received.")
    finally:
        print(f"\nExecution time: {perf_counter() - start:.2f}s\n")


def main() -> None:
    """Run the terminal session until exit or interruption."""
    try:
        asyncio.run(_main())
    except EOFError, KeyboardInterrupt:
        print()
    except RECOVERABLE_ERRORS as exc:
        print(f"Could not start the workflow: {type(exc).__name__}")


if __name__ == "__main__":
    main()
