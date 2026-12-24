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

1. Read the issue and relevant code only. Use `grill-me` when requirements or trade-offs need clarification, then `to-spec` to produce a focused specification. Follow each skill's own output conventions.
2. Spec artifacts: **if `to-spec` defines or creates an output location, use it**. Otherwise write `spec.md`, `plan.md`, and `tasks.md` under `docs/specs/<issue-id>/` (create directories only as needed). Include acceptance criteria, technical approach, and verification; avoid unnecessary boilerplate. Propose an ADR in `docs/adr/` only for consequential architecture decisions.
3. **Wait for human approval before implementation.** For tiny fixes, a short plan may suffice.
4. Delegate TDD test creation to the Testing Worker using `tdd` **before** production implementation. Main Agent implements production code to satisfy the tests; never authors or modifies test files.
5. Run focused tests and local checks. Use `code-review` once the change is ready; address material findings, and rerun relevant checks. Delegate PR preparation to the Utility Worker with `pr` when useful.
6. Open a PR only after verification, report actual command results and unresolved risks, and require human approval before merge or deployment.

## Skills

Use installed skills on demand, reading their instructions rather than duplicating their procedures here. Never assume they are present or invent their behavior.

- `grill-me`: clarify underspecified requests and important decisions before freezing the spec.
- `to-spec`: create a concise implementable spec; honor its output directory if defined, otherwise use `docs/specs/<issue-id>/`.
- `tdd`: Testing Worker owns initial failing tests, regression coverage, and later test maintenance.
- `code-review`: review the completed diff against the spec and backend invariants before PR.
- `pr`: Utility Worker prepares the PR title, description, evidence, and issue link.
- Orca `orchestration`: Main Agent delegates and collects worker results when available.

## Git & Worktree Policy

- Use one feature branch and one Orca worktree per issue.
- Create branches from the latest main.
- Name branches feat/issue-<number> or fix/issue-<number>.
- All workers for an issue operate within its assigned worktree.
- Never commit directly to main.
- Open a pull request targeting main.
- Do not merge, delete branches, or remove worktrees
  without human approval.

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
