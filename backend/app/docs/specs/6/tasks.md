# Issue #6 checklist

- [x] Confirm scope, the HTTP test boundary and model substitutions in the interview.
- [x] Obtain approval for the specification and implementation.
- [x] Publish the approved specification on issue #6.
- [x] Set up a per-test server, isolated memory, deterministic models and failure-safe teardown.
- [x] Verify incremental delivery, a single terminal event and exact public text.
- [x] Verify a dates-only follow-up retains the original destination.
- [x] Verify a fresh thread on the same server cannot inherit that destination.
- [x] Verify disconnect reaches the pending model and releases its resources.
- [x] Resolve and document any reproduced in-scope defects.
- [x] Document the offline command, run verification, simplify and review the diff.
- [x] Include results and unresolved risks in the PR.

## Verification

Before the fix, the disconnect test timed out after five seconds. Repeated cancellation interrupted LangGraph cleanup while the model was still blocked. The SSE response now cancels once and waits for cleanup. The model signaled both cancellation and cleanup before teardown.

All four scenarios passed on three consecutive runs and again after review. The offline suite increased from 184 to 188 passing tests with 12 live tests skipped. Changed Python files passed Ruff. The route passed a targeted mypy check with explicit package bases. The existing 26 lint findings, 12 formatting failures and duplicate chat module error remain outside this change.
