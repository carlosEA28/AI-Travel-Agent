# Implementation and verification for #3

1. The Testing Worker writes failing tests against ChatService using a controllable async graph and the compiled workflow with offline model substitutes. Confirm failures arise from the missing stream method.
2. Share turn setup and final reply checks between service entry points. Keep send_message on its existing single invocation. Use LangGraph's v2 messages and values modes in one async stream. Observe the current turn's transition to ready, filter response chunks, then validate the last snapshot and serialize preferences before completion. Close the iterator on all exit paths.
3. Verify focused streaming tests and existing service regressions, then run the unit and full offline suites, Ruff lint and formatting, and mypy. Compare failures with the unchanged main baseline and check changed files separately. Review against #3 and the backend invariants, resolve material findings and repeat relevant checks.
4. Prepare a PR to main with the results, outstanding risks and issue link. Leave merge and deployment to human approval.
