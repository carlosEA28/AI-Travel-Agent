# Issue #4 implementation plan

1. Establish the frame contract with a failing public encoder test.
2. Add a pure encode_sse(event: StreamEvent) -> bytes function in src/api/sse.py. Serialize the whole event through Pydantic and delimit the frame with two line feeds.
3. Verify all five event types, lossless text, embedded event syntax and frame boundaries. Keep the router and service unchanged.
4. Review the diff, run the API and full offline suites, and compare Ruff and mypy results with the base branch. Include results in the PR.
