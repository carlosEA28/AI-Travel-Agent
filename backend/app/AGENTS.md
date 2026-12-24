# Backend Agent Instructions

Scope: `backend/app/` only. This is the AI Travel Agent backend, not the frontend. Keep this file short; consult `README.md` and the relevant source files for details rather than loading the entire repository.

## Project map

- Python 3.14+, `uv`, FastAPI, Pydantic, LangChain/OpenAI, and LangGraph.
- `src/main.py`: FastAPI entry point; `src/api/`: chat route, schemas, service, and dependencies.
- `src/agents/planner/`: travel extraction, preferences, task dependencies, consolidation, and validation.
- `src/agents/response/`: user-facing plan responses.
- `src/workflows/`: LangGraph state, nodes, edges, and graph construction.
- `src/memory/checkpointer.py`: currently **in-memory** thread state, not durable persistence.
- `src/core/config.py` and `src/llm/factory.py`: settings and LLM construction.
- `tests/unit/` and `tests/integration/`: existing tests. Read `README.md` before changing workflow behavior.

## Commands (run from `backend/app`)

```bash
uv sync --locked
uv run uvicorn src.main:app --reload
uv run pytest tests/unit
RUN_OPENAI_INTEGRATION=0 uv run pytest tests -rs
uv run ruff check .
uv run ruff format --check .
uv run mypy src
```

The Ruff and mypy commands are available through the project's dev dependencies; report failures rather than claiming a clean check. Never run live tests or the playground unless requested: `RUN_OPENAI_INTEGRATION=1`, chat requests, and `scripts/playground.py` call paid external APIs.

## Workflow: issue to PR

1. Read the issue and only the relevant code. Use available specification skills (such as `grill-with-docs` and `to-spec`) when useful; do not assume a skill is installed.
2. For a nontrivial feature, draft concise `spec.md`, `plan.md`, and `tasks.md` under `specs/<issue-id>/` (create that directory only as needed). State acceptance criteria, dependencies, risks, and validation. Propose an ADR under `docs/adr/` only for a consequential architectural decision.
3. **Wait for human approval of the spec before implementing.** For tiny fixes, propose a short plan instead of generating boilerplate.
4. Implement the smallest complete change. Delegate tests before production changes when following TDD; keep work within the approved scope.
5. Run relevant deterministic checks, inspect the diff, and report results, unresolved risks, and any checks not run. Prepare a PR only after validation; never merge or deploy without explicit human approval.

## Orca roles and delegation

- **Main Agent — advanced Codex:** owns specification, architecture, orchestration, and production implementation. It may run tests but **must not author or edit test files**.
- **Testing Worker — intermediate Codex:** exclusively owns writing, updating, and maintaining tests, including TDD's initial failing test. Must not edit production code.
- **Utility Worker — low-cost OpenCode:** documentation, task tracking, commit/PR descriptions; no architectural decisions.
- **Simple Coding Worker — economical OpenCode:** small, clearly scoped production-code changes; no test-file edits or parallel edits to the same files.
- Use the Orca `orchestration` skill to delegate and collect worker results **only if it is available**. Send each worker a clear goal, relevant paths, acceptance criteria, and expected output; avoid dumping full chat history. If orchestration or a required worker is unavailable, report the blocker instead of silently doing that worker's work.
- Delegate only when it saves effort. Keep one owner per file and integrate worker changes deliberately. Limit automatic repair to two attempts before escalating.

## Backend invariants

- Preserve the chat API contract (`POST /api/v1/chat`, thread identity, response status, and preferences) unless the approved spec explicitly changes it.
- Preserve LangGraph state transitions and conversation history. The planner updates structured plans and tasks; clarification and ready responses follow the graph's routing.
- Validate untrusted user/LLM data at boundaries with Pydantic and existing validation helpers. Do not weaken type checks, structured-output guarantees, or guard conditions just to pass tests.
- Prefer small typed functions, dependency injection, existing naming/conventions, and focused diffs. Avoid speculative abstractions, unrelated refactors, or adding dependencies without justification.
- Never commit `.env`, API keys, tokens, personal trip data, or credentials. Never log secrets. Avoid destructive commands or production actions without approval.
- For a failed test: fix production code if implementation is wrong; ask the Testing Worker to change a test only if the expectation is demonstrably incorrect. Never weaken assertions merely to turn checks green.
