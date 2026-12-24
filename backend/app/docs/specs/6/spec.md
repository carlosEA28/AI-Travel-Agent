# Verify incremental SSE delivery and thread continuity

## Problem Statement

The route tests use a simulated chat service. They cannot show whether a client receives text over a socket while the graph is still generating, whether the next request retains the trip, or whether disconnecting stops generation.

## Solution

Exercise POST /api/v1/chat/stream over loopback HTTP in four independent offline tests. Keep the FastAPI route, ChatService, graph, agents, preference consolidation and validation in the request path.

## User Stories

1. As a traveler, I want to start reading while the assistant is still composing the reply.
2. As a traveler, I want to see the assistant's answer once, in order, without internal planning text.
3. As a client developer, I want one final event so that I can tell when a turn is complete.
4. As a traveler, I want to supply dates in a follow-up without repeating my destination.
5. As a traveler, I want a fresh chat to start without preferences from a previous trip.
6. As a traveler, I want closing the chat to stop any pending generation.
7. As a contributor, I want repeatable tests without credentials, paid requests or leftover servers.

## Implementation Decisions

- Run a fresh Uvicorn server on 127.0.0.1 with an OS-assigned port per test. Share one isolated in-memory checkpointer across requests in that test.
- Replace only the two LLMs. The planner model returns structured changes for the current turn. The response model emits controlled fragments through the graph and signals cancellation and cleanup.
- Bound startup, streaming, synchronization and shutdown waits. Use explicit signals for ordering. Always close connections, release blocked work, restore overrides and stop the server, including on assertion failure.
- Limit production changes to defects reproduced by these tests. Preserve both public chat contracts and document the evidence for each fix.

## Testing Decisions

Extend the route tests' SSE checks and the service tests' controlled generation scenarios to real HTTP. Assert observable events and model cleanup. Read complete SSE frames independently of network chunk boundaries.

1. **Incremental delivery.** Block the final fragment until the client reads the first expected token. A status event alone cannot unlock generation. Release the gate and read to EOF. Verify ordered fragments, exact reply text once, no private planner content and exactly one final done event with no error. Apply these completion checks to every successful turn.
2. **Continuity.** Request an itinerary for Recife without dates. Verify awaiting_clarification and capture the returned thread ID. Reuse it to provide only dates. Verify the same ID throughout, plan_ready, Recife and both dates in the final preferences. The second model result must omit Recife.
3. **Isolation.** Establish a destination in one conversation. In the same server instance, send the dates without a thread ID and without a destination. Verify a different ID, no inherited destination and a request for clarification.
4. **Disconnect.** Close the HTTP response after the first token while the final fragment is blocked. Require the model to signal interrupted generation and resource cleanup before test teardown releases the gate or stops the server. A disconnected client need not receive a terminal event.

## Out of Scope

Injected provider failures, concurrent requests, recovery after interruption, additional validation cases, real provider calls, durable storage, mobile changes and unrelated refactoring.

## Further Notes

Issue #5 introduced the endpoint. Document the offline command and include actual verification results in the pull request. Live provider calls remain opt-in.
