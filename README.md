# AI Travel Agent

An AI-powered travel agent that turns a conversation into a travel plan. The project is split into two parts:

- **Backend** (`backend/app/`): FastAPI + LangGraph API that manages conversation threads, extracts user preferences, consolidates travel planning tasks, and generates conversational responses about travel plans.
- **Mobile** (`mobile/`): Expo (React Native) app with the **Linha Viva** design system and an interactive travel planning prototype (Living Line).

---

## What was implemented

### Backend — conversational travel planning

- **Chat API** (`POST /api/v1/chat`): exposes threaded travel planning. Creates or resumes a conversation, assigns a unique ID to each message, and returns `message`, `thread_id`, `status`, and `preferences`.
- **Chat turn streaming**: `ChatService` streams LangGraph chat turns through the chat service, with the stream event schema defined (`src/api/schemas/stream.py`).
- **Planner**: extracts preferences, validates details (conflicts, missing information), consolidates and corrects tasks across turns, and orders execution via the dependency resolver (flight/hotel/destination research runs independently; itinerary depends on selected research tasks; budget check uses selected flight, hotel, and itinerary tasks).
- **Workflow (LangGraph)**: returns a clarification question when details are missing; otherwise verifies tasks exist and the response agent explains the updated plan. Previous plans are retained and the agent replies when the travel plan is ready.
- **Response agent**: generates conversational responses from current and previous travel plans.
- **Conversational playground**: runs the flow without starting FastAPI, with thread commands (`/new`, `/thread`, `/threads`, `/switch`), inspection (`/history`, `/state`), and optional workflow debugging (`/debug`).
- **Tests**: unit tests for chat route and service (mocked models), optional OpenAI integration tests for the planner (may incur charges), and chat stream tests.
- **Interactive documentation**: travel planning flow diagram (`docs/trip-planning.svg`, `.html`, `.json`, `.png`).
- **Configuration**: Python 3.14+, `uv`, FastAPI, Pydantic, LangChain/OpenAI, LangGraph. Thread state kept in-memory (in-memory checkpointer).

### Mobile — app and travel prototype

- **Linha Viva design system**: design tokens, typography, and components (button, icon, themed text, bottom sheet, route line, voice wave, animated icon).
- **Interactive prototype** (`design/prototype/index.html`): travel planning and itinerary flow in English, eight screens (assistant, planning, summary, explore, itinerary, budget, review, trips), simulated voice input, BRL (Brazilian reais) budget, and reduced motion support.
- **Design documentation**: `design/README.md`, `design/PRODUCT.md`, visual directions (Living Line, Travel Journal, Departures Board), experience (assistant, architecture, language and data), market research, per-screen prototype plans, and polish report.
- **Mobile skills**: Archify skills installed (animation, Apple/Emil design, Sonner, Break UI, Impeccable, UI/UX Pro Max, and others), locked in `mobile/skills-lock.json`.

### Infrastructure and tooling

- **Archify skills**: skills installed and locked in the backend (`code-review`, `grill-me`, `pr`, `skill-creator`, `tdd`, `to-spec`) and in the mobile app, registered in `skills-lock.json` and `mobile/skills-lock.json`.
- **AGENTS.md**: AI development agent instructions for backend and mobile, including Git/worktree policy, Orca roles (four roles, three model tiers), and issue → PR workflow.
- **VS Code**: Python interpreter and analysis paths configured.
- **Git**: generated Python caches and review files no longer tracked.

---

## Getting started

### Backend

All commands below run from `backend/app/`.

```bash
# Install dependencies
uv sync --locked

# Start the API (FastAPI + uvicorn)
uv run uvicorn src.main:app --reload

# Run unit tests (no OpenAI calls)
uv run pytest tests/unit

# Run the full suite with live integrations disabled
RUN_OPENAI_INTEGRATION=0 uv run pytest tests -rs
```

Environment variables (in `backend/app/.env`):

```dotenv
OPENAI_API_KEY=<your-api-key>
OPENAI_MODEL=<model-that-supports-structured-outputs>
```

Example request:

```bash
curl -sS http://127.0.0.1:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Find flights to Rome for two people."}'
```

Detailed documentation: [`backend/app/README.md`](backend/app/README.md)

### Mobile

All commands below run from `mobile/`.

```bash
# Install dependencies
npm ci

# Start the Expo development server
npx expo start

# Lint and typecheck
npx expo lint
npx tsc --noEmit
```

**Interactive prototype** (no Expo, API keys, or backend required):

Open `mobile/design/prototype/index.html` directly in a browser, or serve it locally:

```sh
python3 -m http.server 4186 --bind 127.0.0.1 --directory mobile/design/prototype
```

Detailed documentation: [`mobile/README.md`](mobile/README.md)

---

## Repository structure

```
.
├── backend/app/          # Backend FastAPI + LangGraph (Python 3.14+, uv)
│   ├── README.md
│   ├── AGENTS.md         # AI development agent instructions
│   ├── docs/             # Diagrams and specifications (trip-planning, specs/)
│   ├── src/              # Source code (API, agents, workflows, memory, core, llm)
│   ├── tests/            # Unit and integration tests
│   └── scripts/          # Conversational playground
├── mobile/               # Expo app + design prototype
│   ├── README.md
│   ├── AGENTS.md
│   ├── design/           # Design documentation, prototype, screenshots
│   ├── src/              # Expo source code (app, components, hooks, constants, theme)
│   └── skills-lock.json
├── skills-lock.json      # Locked Archify skills (backend)
├── .gitignore
└── README.md             # This file
```

---

## License

See `mobile/LICENSE` for the mobile application.