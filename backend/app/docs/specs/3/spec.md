# Stream a chat turn through ChatService

## Problem Statement

A client currently waits for an entire assistant reply before it can show anything. Travelers need to see progress and read the first available reply text while the model is still generating.

## Solution

Expose an asynchronous stream of typed events for one chat turn. The client can show progress, append reply fragments in order and trust the final status and preferences only after successful validation.

## User Stories

1. As a traveler, I want a new thread ID so that I can continue a trip later.
2. As a returning traveler, I want each turn to use my existing thread so that my previous answers inform the plan.
3. As a client developer, I want every event to carry the same thread ID so that I can associate it with the right conversation.
4. As a traveler, I want to know when planning starts so that I know my request was received.
5. As a traveler, I want to see when the assistant begins composing a ready plan so that I can distinguish that step from planning.
6. As a traveler, I want the first available reply fragment immediately so that I can start reading before generation ends.
7. As a traveler, I want spaces and line breaks preserved so that the assembled reply reads exactly as written.
8. As a traveler, I want a clarification question once so that I know which details to supply.
9. As a traveler, I want to answer on the same thread so that the assistant can finish planning.
10. As a client developer, I want a complete reply even when the model provides no fragments so that I can use one display path.
11. As a client developer, I want the final status and JSON-compatible preferences so that I can update the trip view.
12. As a traveler, I want private history, planning and tool data kept out of the reply so that only intended content appears.
13. As a client developer, I want stale, incomplete or conflicting replies to fail so that I never mark them complete.
14. As a traveler, I want failures to avoid revealing internal details so that a partial response stays safe to display.
15. As a client developer, I want cancellation to stop upstream work so that an abandoned turn releases its resources.
16. As an existing API consumer, I want the current request and response contract preserved so that I can keep using it unchanged.

## Implementation Decisions

- Add ChatService.stream_message using the existing ChatRequest and StreamEvent contracts. Reuse or create a thread UUID, assign a fresh ID to the human message and use the existing checkpoint configuration for exactly one graph run.
- Emit start with empty data, then status with planning. For the ready path, emit generating_response once before the first token, including the fallback case. Ignore any carried-over ready status from a previous turn.
- Consume message chunks and state snapshots from the same run. Forward only user-facing assistant text chunks from response_node, preserving whitespace. Exclude planner output, tools, non-text data, history and complete message echoes.
- Validate the last assistant reply and latest human ID using the same rules as send_message. Accept only a completed plan_ready or awaiting_clarification turn. The clarification path bypasses the response model and emits its validated question as one token.
- When no text chunks arrived, emit the validated reply once. Otherwise require exact equality between concatenated tokens and the final reply. Even a missing suffix fails. Never append a correction or replay a streamed reply.
- Emit one terminal done with status and JSON-compatible preferences, including null when absent. On failure, including after partial output, emit one terminal error with the message “Unable to complete the chat response.” No event follows a terminal event. Close the upstream stream on exit and propagate cancellation without an error event.

## Testing Decisions

- Test observable events at the public ChatService boundary, following the existing service regression tests. Use a controlled async graph that pauses before completion to prove the first fragment is available without relying on timing.
- Exercise a real compiled graph with an in-memory checkpoint and fake model calls. Verify one clarification without response generation, then a ready reply on the same thread.
- Check ordering, IDs, exact text, filtering, fallback, preference serialization, stale or invalid turns, partial failures, strict mismatches, cancellation and cleanup. Assert exhaustion after terminal events. Keep existing REST and send_message regressions passing offline.

## Out of Scope

HTTP streaming, SSE framing, frontend and voice changes, durable storage, live provider calls and changes to graph routing.

## Further Notes

This extends the event schema from #1. A client should treat text received before an error as incomplete.
