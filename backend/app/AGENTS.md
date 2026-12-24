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

1. Read the issue and relevant code only. **Before invoking `grill-me`, briefly explain the issue to the human in plain language (2–4 sentences): the problem, intended outcome, and relevant backend area. Distinguish stated requirements from assumptions; do not propose a solution or generate spec artifacts yet.** Then invoke `grill-me` and interview the human before generating any spec or plan. Ask focused questions about requirements, acceptance criteria, edge cases, constraints, and meaningful trade-offs. Wait for answers; do not silently fill gaps or run `to-spec` early. After the interview is complete, invoke `to-spec` and follow its output conventions. If `grill-me` is unavailable, ask the questions directly and wait for answers.
2. Spec artifacts: **if `to-spec` defines or creates an output location, use it**. Otherwise write `spec.md`, `plan.md`, and `tasks.md` under `docs/specs/<issue-id>/` (create directories only as needed). Include acceptance criteria, technical approach, and verification; avoid unnecessary boilerplate. Propose an ADR in `docs/adr/` only for consequential architecture decisions.
3. **Wait for human approval before implementation.** For tiny fixes, a short plan may suffice.
4. Delegate TDD test creation to the Testing Worker using `tdd` **before** production implementation. Main Agent implements production code to satisfy the tests; never authors or modifies test files.
5. Run focused tests and local checks. Use `code-review` once the change is ready; address material findings, and rerun relevant checks. Delegate PR preparation to the Utility Worker with `pr` when useful.
6. Open a PR only after verification, report actual command results and unresolved risks, and require human approval before merge or deployment.

## Skills

Use installed skills on demand, reading their instructions rather than duplicating their procedures here. Never assume they are present or invent their behavior.

- `grill-me`: **mandatory first step** for each new feature/issue; interview the human and resolve uncertainties **before** `to-spec`.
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

Choose **four roles, three model tiers** using a **generation-aware capability policy**, not pinned model IDs. At delegation time, inspect the models actually offered by the connected Orca provider, when this information is available:

1. **Top tier:** choose the most capable available coding/reasoning model for the Main Agent (illustrative families: Claude Opus, Codex Astra).
2. **Intermediate tier:** choose the capable mid-tier coding model from the newest available generation for the Testing Worker and Intermediate Coding Worker (illustrative families: Claude Sonnet, Codex Sol). Prioritize coding/testing reliability over the newest version number alone.
3. **Free tier:** choose a reliable free OpenCode model for mechanical and very small tasks.

Examples indicate **model families/roles**, not permanent identifiers or verified current rankings. New releases may change the actual choices. Do not infer capability from model names alone. Never silently fall back from intermediate/free to the most expensive model: if the tier cannot be verified or selected, disclose it and ask for an explicit configuration/selection. Check the worker model reported by Orca where possible; the instructions here do not configure Orca automatically.

- **Main Agent — top-tier available Codex:** owns the interview, specification, architecture, orchestration, and complex production implementation. May execute checks but **must not author or edit test files**.
- **Testing Worker — latest-generation capable intermediate Codex:** owns all unit/integration test creation and maintenance, including the initial failing tests for TDD. Does **not** edit production code.
- **Utility Worker — good free OpenCode model:** handles extremely easy, bounded work such as simple types/enums, mechanical edits, documentation, task updates, and PR descriptions. For types/enums, follow an approved contract; do not invent schemas or make design decisions. Does not edit test files.
- **Intermediate Coding Worker — same latest-generation intermediate Codex tier as Testing:** handles changes beyond the reliable capability of the free OpenCode worker but not difficult enough to justify the top-tier Main Agent. Keep this worker's tasks bounded, such as localized business logic or contained refactors. Does not edit test files.

Routing order: free OpenCode for trivial work → intermediate Codex for moderate work/tests → top-tier Main Agent for architectural or complex work. Do not spawn a new top-tier worker if an intermediate worker is sufficient. The Main Agent is the only orchestrator; workers do not independently spawn workers.

Use the Orca `orchestration` skill to delegate and collect results **only when available**. Give each worker a clear objective, relevant file paths, acceptance criteria, expected output, and allowed edit scope—not the entire chat. If the selected worker/model cannot be configured or confirmed, report that instead of pretending that model was used. Maintain one owner per file; avoid overlapping edits and parallel conflicts. Delegate only when worthwhile and limit automated repair to two attempts before escalation.

## Mandatory Simplification Pass

After implementation and before code review, inspect the
entire diff and evaluate:

- Can this implementation be simpler?
- Can any abstraction be removed?
- Are all new files necessary?
- Are all new classes necessary?
- Is there unnecessary duplication?
- Can nested logic be simplified?
- Are existing utilities being reused?
- Is the implementation easy to explain?
- Is any code solving a problem outside the current issue?

Apply justified simplifications while preserving behavior.

Delegate test execution to the Testing Worker after changes.

Do not reduce readability, correctness, maintainability,
or safety merely to decrease line count.

## Backend invariants

- Preserve the chat API contract (`POST /api/v1/chat`, thread identity, response status, and preferences) unless the approved spec explicitly changes it.
- Preserve LangGraph state transitions and conversation history. The planner updates structured plans and tasks; clarification and ready responses follow the graph's routing.
- Validate untrusted user/LLM data at boundaries with Pydantic and existing validation helpers. Do not weaken type checks, structured-output guarantees, or guard conditions just to pass tests.
- Prefer small typed functions, dependency injection, existing naming/conventions, and focused diffs. Avoid speculative abstractions, unrelated refactors, or adding dependencies without justification.
- Never commit `.env`, API keys, tokens, personal trip data, or credentials. Never log secrets. Avoid destructive commands or production actions without approval.
- For a failed test: fix production code if implementation is wrong; ask the Testing Worker to change a test only if the expectation is demonstrably incorrect. Never weaken assertions merely to turn checks green.
