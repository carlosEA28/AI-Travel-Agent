# Issue #5 implementation plan

1. Use the #4 encoder from PR #15. Start with a failing HTTP test that pauses the fake service after the first fragment and observes the ASGI send channel.
2. Extend the existing chat router with a streaming response and explicit OpenAPI metadata. Reuse the existing validation, dependency and async service. Send each frame directly.
3. Exercise terminal events and unexpected failures after a partial reply. Preserve the thread ID and safe error message. Ensure closing the response releases the upstream iterator even when a send is interrupted.
4. Verify validation, cancellation, one turn per request, JSON compatibility and the offline suite. Compare static checks with the baseline and review only the route changes against the encoder commit.
