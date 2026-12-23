# AI Travel Agent

The backend turns a conversation into a travel plan. Try it in the
[terminal](#conversational-playground) or send a [chat request](#chat-api).
The mobile app does not call this endpoint yet.

## Trip planning flow

[![A chat turn opens a thread, updates the plan and returns either a clarification question or a plan after checking the reply.](docs/trip-planning.png)](docs/trip-planning.svg)

[Full diagram with step descriptions](docs/trip-planning.svg) ·
[Interactive Archify diagram](docs/trip-planning.html) ·
[Editable source](docs/trip-planning.json)

To explore the interactive version, open `backend/app/docs/trip-planning.html`
in a browser. On GitHub, select **Download raw file** first. The downloaded
file works offline without a running server or an Archify installation.

1. The [chat service](src/api/services/ChatService.py) creates or resumes a
   thread and gives the new message a unique ID.
2. The [planner](src/agents/planner/agent.py) reads the conversation and
   previous plan. It merges corrections, adds or cancels tasks and
   [checks the details](src/agents/planner/validation.py) for conflicts.
3. The [workflow](src/workflows/graph.py) returns a clarification question
   when details are missing. Otherwise, it checks that tasks exist and the
   [response agent](src/agents/response/agent.py) explains the updated plan.
4. The service checks that the reply belongs to this turn. It rejects
   empty replies, tool calls and replies to another message.

### What a ready plan means

The [dependency resolver](src/agents/planner/dependencies.py) orders proposed
tasks. Flight, hotel and destination research can run independently. The
itinerary depends on selected research tasks, and the budget check uses the
selected flight, hotel and itinerary tasks. Execution, live searches and
bookings are still pending.

To edit the diagram, restore the project skills with `npx skills install --frozen-lockfile`
from the repository root. Edit [the workflow JSON](docs/trip-planning.json)
and update its source references when the backend changes.

## Setup

Use Python 3.14 or later and `uv`. Run all commands from `backend/app`, the
directory containing [pyproject.toml](pyproject.toml).

```bash
uv sync --locked
```

The [unit tests](#run-tests-without-api-calls) run without credentials.
To use the playground, start the server, or run live integration tests, set
the following variables in your environment or in `backend/app/.env`.
Replace the placeholders and keep the file out of Git.

```dotenv
OPENAI_API_KEY=<your-api-key>
OPENAI_MODEL=<model-that-supports-structured-outputs>
```

## Chat API

Start FastAPI from `backend/app` with the settings above.

```bash
uv run uvicorn src.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or send a request from another
terminal. **Chat requests and playground messages call OpenAI and may incur charges.**

```bash
curl -sS http://127.0.0.1:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Find flights to Rome for two people."}'
```

The [response](src/api/schemas/ChatResponse.py) includes `message`, `thread_id`,
`status` and the current `preferences`. For a follow-up, replace the example
UUID below with the returned `thread_id`. Omit it to start another trip.

```bash
curl -sS http://127.0.0.1:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"thread_id":"8e1250cc-d791-4730-b62c-916efe3fb1ba","message":"From São Paulo on 15 July 2027."}'
```

| Status | What to do next |
| --- | --- |
| `awaiting_clarification` | Answer the question in `message` using the same thread ID. |
| `plan_ready` | Review the reply and preferences. Send changes in the same thread. |

The [checkpointer](src/memory/checkpointer.py) keeps history in memory.
Threads are local to one process and disappear on restart or reload.

## Conversational playground

Run the [playground](scripts/playground.py) without starting FastAPI.

```bash
uv run python -m scripts.playground
```

The playground prints the assistant's reply and elapsed time. End a line
with a comma to continue typing. Messages share the active thread.

| Commands | Purpose |
| --- | --- |
| `/new`, `/thread`, `/threads`, `/switch <thread_id>` | Start, identify, list or switch conversations. |
| `/history`, `/state` | Inspect messages or the current workflow state. |
| `/debug` | Toggle workflow details after each turn. |
| `/help`, `/exit` | Show commands or discard sessions and quit. |

## Run tests without API calls

The unit tests use mock models. Run the API tests alone or the full
suite with live integrations disabled.

```bash
# Run the route and chat service tests
uv run pytest tests/unit/api

# Run the full suite and show why live tests were skipped
RUN_OPENAI_INTEGRATION=0 uv run pytest tests -rs
```

## OpenAI integration tests

**These commands make live API calls and may incur charges.**
Set `RUN_OPENAI_INTEGRATION=1` only for the command you want to run.

The [Planner tests](tests/integration/agents/planner/test_planner.py) cover
complete and incomplete requests, hotel-only and flight-only searches,
informal Portuguese, conflicting details, prompt injection, and requests
unrelated to travel.

```bash
RUN_OPENAI_INTEGRATION=1 uv run pytest tests/integration/agents/planner
```

The [model test](tests/integration/llm/test_openai.py) checks the response
and prints token usage metadata.

```bash
RUN_OPENAI_INTEGRATION=1 uv run pytest -s tests/integration/llm/test_openai.py
```
