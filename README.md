# AI Travel Agent

AI Travel Agent turns a conversation into a structured trip plan. Travelers can supply details over several messages, answer follow-up questions and revise earlier choices without repeating the entire request.

## Current capabilities

| Status | Scope |
| --- | --- |
| Implemented | Text chat over HTTP and Server-Sent Events (SSE), a terminal playground, preference extraction, task planning, clarification and in-memory conversation history. |
| Partial | The LiveKit worker accepts voice input. Audio input and Portuguese transcription were manually tested with LiveKit Cloud. OpenAI text-to-speech is configured. Connecting transcripts to `ChatService` and returning spoken replies are still pending. |
| Prototype | The Expo app includes Linha Viva UI components. A separate browser prototype simulates the planning experience, including voice input. Neither client calls the chat API yet. |

**Planning stops at a conversational reply.** The planner can describe flight and hotel searches, destination research, itinerary creation and budget checks. It does not execute travel tools, retrieve live prices or make reservations.

## Architecture

```mermaid
flowchart LR
    Client[HTTP client] -->|JSON or SSE| API[FastAPI]
    API --> Service[ChatService]
    Service --> Graph[LangGraph workflow]
    CLI[Terminal playground] --> Graph
    Graph <--> Memory[In-memory checkpoints]
    Graph --> Models[LangChain and OpenAI]
    Room[LiveKit room] --> Worker[Python voice worker]
    Worker -.->|Pending integration| Service
```

The Python backend uses Pydantic to validate structured model output. LangGraph routes each turn to a clarification question or a plan summary. Both HTTP endpoints share thread state within one process. Restarting the process clears its conversations.

See the [backend guide](backend/app/README.md) for the workflow, configuration, stream format, voice worker and tests.

## Run the backend

Install [uv](https://docs.astral.sh/uv/) and use Python 3.14 or later.

```sh
git clone https://github.com/carlosEA28/AI-Travel-Agent.git
cd AI-Travel-Agent/backend/app
uv sync --locked
```

Create `backend/app/.env` with your OpenAI settings. Choose a chat model that supports structured outputs. Live requests may incur charges.

```dotenv
OPENAI_API_KEY=<your-openai-api-key>
OPENAI_MODEL=<your-chat-model>
```

Start FastAPI with `uv run uvicorn src.main:app --reload`. Open [Swagger UI](http://127.0.0.1:8000/docs) or try a turn from another terminal.

```sh
curl -sS http://127.0.0.1:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Help me plan a five-day trip to Lisbon."}'
```

Reuse the returned `thread_id` to refine the plan. For incremental replies, use [POST /api/v1/chat/stream](backend/app/README.md#streaming-reply).

Other commands run independently from `backend/app/`.

| Task | Command |
| --- | --- |
| Start the terminal playground | `uv run python -m scripts.playground` |
| Start the [voice worker](backend/app/README.md#voice-worker) with LiveKit credentials | `uv run python -m src.voice.worker dev` |
| Run [offline tests](backend/app/README.md#testing) | `RUN_OPENAI_INTEGRATION=0 uv run pytest tests -rs` |

## Mobile and design prototype

The [mobile project](mobile/README.md) uses Expo, React Native and TypeScript. With Node.js and npm installed, run these commands from `mobile/`.

```sh
npm ci
npx expo start
```

Run `npx expo lint` and `npx tsc --noEmit` for static checks.

The [Living Line prototype](mobile/design/prototype/index.html) covers eight screens, from the assistant to itinerary, budget and trip review. It runs without Expo, API keys or a backend. Open the HTML file directly or serve it from the repository root and visit [localhost:4186](http://127.0.0.1:4186).

```sh
python3 -m http.server 4186 --bind 127.0.0.1 --directory mobile/design/prototype
```

See the [design documentation](mobile/design/README.md) and [product brief](mobile/design/PRODUCT.md) for interaction details.

## Development roadmap

- Route final transcripts through `ChatService` using the participant's thread ID.
- Synthesize assistant replies and verify the full conversation in LiveKit Cloud.
- Connect the mobile interface to the chat API and render streamed replies.
