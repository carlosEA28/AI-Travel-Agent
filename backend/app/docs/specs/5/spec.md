# Stream a chat turn over HTTP

## Problem Statement

Travelers currently wait for the entire chat turn before seeing any reply text, even when the graph has produced a useful fragment.

## Solution

Add POST /api/v1/chat/stream so a client can consume ordered SSE events as soon as they become available.

## User Stories

1. As a traveler, I want the first fragment before generation finishes so that I can start reading immediately.
2. As a returning traveler, I want my thread ID to reach the existing chat service so that my conversation continues.
3. As a client developer, I want a single turn per request so that retries are never implicit.
4. As a client developer, I want invalid UUIDs and missing messages rejected with HTTP 422 so that I can fix requests before streaming.
5. As a client developer, I want ordered frames with caching disabled so that I can reconstruct a fresh reply.
6. As a client developer, I want a single terminal event so that I can distinguish success from incomplete text.
7. As a traveler, I want failures to exclude exception details so that private data stays private.
8. As a traveler, I want leaving the chat to cancel the pending work so that resources are released.
9. As a client developer, I want OpenAPI to describe the streaming response so that I can select the correct parser.
10. As an existing consumer, I want the JSON chat endpoint to keep its current behavior so that my integration continues to work.

## Implementation Decisions

- Reuse ChatRequest, get_chat_service, ChatService.stream_message and the encoder from #4. Stream one frame at a time as text/event-stream with caching disabled.
- Stop at done or error. On an unexpected exception after streaming begins, emit one generic error on the same thread with the safe service message. Never send done after an error.
- Close the upstream iterator on exit and propagate cancellation. Keep the JSON route unchanged.

## Testing Decisions

Use the public API with an injected fake service. Verify request validation, one call, headers, decoded event order, terminal behavior, exception privacy, OpenAPI and JSON compatibility. Drive ASGI directly with controlled progress to observe the first token before completion and verify cancellation and cleanup on disconnect. Keep all checks offline.

## Out of Scope

Changes to the graph, model, event schema, mobile client, persistence, retry behavior and live provider tests.

## Further Notes

Depends on #3 and the separate encoder PR for #4. A partial reply followed by an error is incomplete.
