# Issue #6 implementation plan

1. After approval, have the Testing Worker exercise the public endpoint with a real loopback server and isolated graph. Add one scenario at a time. Record the initial result and distinguish fixture failures from product defects.
2. Use deterministic model outputs and a private planner marker. Check the first token before releasing the last one. Drain completed streams through EOF to detect duplicates and trailing events.
3. Exercise a dates-only update both with the original thread ID and in a fresh conversation. Verify public preferences. Observe cancellation and cleanup while generation is blocked, before fixture teardown.
4. For any demonstrated production defect, keep the failing test, apply the smallest compatible fix and verify it. If the current behavior passes, leave production unchanged.
5. Document the focused offline command in the backend README. Repeat the focused tests, check failure-path teardown, run the offline suite and static checks, then simplify and review the diff. Record results and any baseline failures in the PR.

## Verification

Run from the backend application directory with locked dependencies installed. The first command targets the proposed integration module.

```bash
RUN_OPENAI_INTEGRATION=0 uv run pytest tests/integration/api/test_chat_stream.py -q
RUN_OPENAI_INTEGRATION=0 uv run pytest tests -rs
uv run ruff check .
uv run ruff format --check .
uv run mypy src
```
