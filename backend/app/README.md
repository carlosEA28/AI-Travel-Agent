# AI Travel Agent backend

This Python service collects trip details over multiple turns. FastAPI exposes JSON and streaming chat, and a terminal playground runs the same LangGraph workflow directly. A separate LiveKit worker handles voice input.

**Current scope:** The planner identifies tasks and asks for missing information. A ready plan can describe searches, research, itinerary work and budget checks. No graph node executes travel tools, queries live inventory or books a trip.

## Local setup

Run all commands from `backend/app/`. Use Python 3.14+ and [uv](https://docs.astral.sh/uv/).

```sh
uv sync --locked
```

Create `.env` in this directory. Replace the placeholders locally and keep credentials out of version control.

```dotenv
OPENAI_API_KEY=<your-openai-api-key>
OPENAI_MODEL=<chat-model-with-structured-output-support>

# Required only for the voice worker
LIVEKIT_URL=<your-livekit-websocket-url>
LIVEKIT_API_KEY=<your-livekit-api-key>
LIVEKIT_API_SECRET=<your-livekit-api-secret>
```

[Settings](src/core/config.py) loads both OpenAI fields at import time, including for the worker. Optional settings include `APP_NAME`, `APP_ENV`, `DEBUG`, `OPENAI_TIMEOUT`, `OPENAI_TEMPERATURE` and `OPENAI_MAX_RETRIES`. The planner and response agent explicitly request three retries.

**Usage costs:** Chat turns, playground messages, live tests and voice processing can incur provider charges.

### FastAPI

```sh
uv run uvicorn src.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or use the [examples below](#chat-api).

### Conversational playground

```sh
uv run python -m scripts.playground
```

Enter a message or end a line with a comma to continue typing. Use `/debug`, `/history` and `/state` to inspect a turn. Use `/new`, `/threads` and `/switch <thread_id>` to compare conversations. Type `/help` for all commands or `/exit` to discard the sessions.

## Planning workflow

```mermaid
flowchart TD
    Turn[New message and saved thread state] --> P[planner_node]
    P --> Q{Requires clarification?}
    Q -->|Yes| C[clarification_node]
    C --> Ask[awaiting_clarification]
    Q -->|No| R[plan_ready_node]
    R --> A[response_node]
    A --> Reply[plan_ready]
```

1. **Extract.** The [planner](src/agents/planner/agent.py) gives the latest message, conversation history and previous plan to LangChain's OpenAI chat model. Structured output uses the Pydantic [PlannerTurn schema](src/agents/planner/schemas.py) for preferences, proposed tasks and edits.
2. **Consolidate.** Python merges changes into the previous plan, handles cleared fields and cancelled tasks, and can start a new trip. Preferences include dates, travelers, budget, currency, interests and lodging.
3. **Validate.** [Deterministic rules](src/agents/planner/validation.py) check date conflicts and task-specific requirements. For example, flight planning needs a destination, origin, departure date and traveler count. [Dependency resolution](src/agents/planner/dependencies.py) removes duplicate task types and rebuilds dependencies from selected tasks only.
4. **Reply.** The [graph](src/workflows/graph.py) returns a clarification question directly or checks that tasks exist and calls the response agent with the current and previous plans. Both paths end the turn. A follow-up starts another turn.

### Conversation memory

`ChatService` creates a UUID when `thread_id` is omitted. Both endpoints use it as the LangGraph checkpoint key. Reuse the ID for corrections or follow-ups. Omit it for a separate history and plan.

The [in-memory checkpointer](src/memory/checkpointer.py) is local to one process. Reloads and restarts clear state. Separate server workers and playground processes do not share it. Thread IDs separate conversations but provide no access control.

## Chat API

Both endpoints accept a JSON object with a string `message` and an optional UUID `thread_id`. Send nonblank text.

### JSON reply

```sh
curl -sS http://127.0.0.1:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Help me plan a one-way flight to Rome for two."}'
```

Example response with preferences abbreviated for readability.

```json
{
  "thread_id": "8e1250cc-d791-4730-b62c-916efe3fb1ba",
  "message": "Where are you flying from and when do you want to leave?",
  "status": "awaiting_clarification",
  "preferences": {"destination": "Rome", "travelers": 2}
}
```

For `awaiting_clarification`, answer the question in the same thread. For `plan_ready`, review the summary and send any revisions. The API exposes preferences and keeps the task list internal.

### Streaming reply

Replace the example UUID with the one from your first response. Use `curl -N` to display events as they arrive.

```sh
curl -N http://127.0.0.1:8000/api/v1/chat/stream \
  -H 'Content-Type: application/json' \
  -H 'Accept: text/event-stream' \
  -d '{"message":"From Lisbon on 2027-10-10.","thread_id":"8e1250cc-d791-4730-b62c-916efe3fb1ba"}'
```

Each UTF-8 SSE frame ends with a blank line. Parse the `data:` line as JSON.

```text
event: status
data: {"event":"status","thread_id":"8e1250cc-d791-4730-b62c-916efe3fb1ba","data":{"status":"planning"}}

```

| Event | Client action |
| --- | --- |
| `start` | Save the thread ID. |
| `status` | Display `planning`, then `generating_response` for ready plans. |
| `token` | Append `data.text` in order. A clarification arrives in one fragment. |
| `done` | Read final `data.status` and `data.preferences`. The reply text is already in the fragments. |
| `error` | Show `data.message` and treat the reply as incomplete. |

A completed stream ends with either `done` or `error`. Disconnecting cancels pending generation. See the [event schema](src/api/schemas/stream.py) and [streaming service](src/api/services/ChatService.py).

## Voice worker

Set all three LiveKit values in `.env` and run the worker in a separate terminal.

```sh
uv run python -m src.voice.worker dev
```

```mermaid
flowchart LR
    Room[LiveKit room] --> Session[AgentSession]
    Session --> VAD[Silero VAD]
    Session --> STT[OpenAI STT]
    STT -.->|Pending| Chat[ChatService]
    Chat -.->|Pending| TTS[OpenAI TTS]
    TTS -.->|Spoken reply pending| Room
```

- **Implemented.** The [worker](src/voice/worker.py) validates credentials, connects to a room and tracks a `VoiceSession` with a UUID per participant identity. It closes records on disconnect and releases resources on shutdown. Silero VAD detects speech turns.
- **Manually tested with LiveKit Cloud.** Voice input and Portuguese transcription using `gpt-4o-mini-transcribe` (`pt`).
- **Pending.** OpenAI TTS is configured with `gpt-4o-mini-tts` and voice `ash`. The worker still needs to send transcripts to `ChatService`, preserve the participant's chat thread and play spoken replies end to end.

## Testing

After installing dependencies, use nonempty placeholder values for the two OpenAI settings for offline runs. No real credentials are required.

```sh
RUN_OPENAI_INTEGRATION=0 uv run pytest tests -rs
uv run pytest tests/unit/api
RUN_OPENAI_INTEGRATION=0 uv run pytest tests/integration/api/test_chat_stream.py -q
```

The [streaming integration tests](tests/integration/api/test_chat_stream.py) start local Uvicorn servers and use model doubles to verify incremental delivery, thread continuity, isolation and disconnect cancellation. Voice unit tests cover startup and lifecycle handling.

For **optional paid tests**, configure valid OpenAI settings and explicitly enable the planner and model integrations.

```sh
RUN_OPENAI_INTEGRATION=1 uv run pytest tests/integration/agents/planner tests/integration/llm
```

See the [repository roadmap](../../README.md#development-roadmap) for the next integration steps.
