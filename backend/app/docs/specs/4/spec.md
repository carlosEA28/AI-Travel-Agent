# Encode chat events as SSE frames

## Problem Statement

Clients need an unambiguous way to separate chat events while preserving the exact text of a reply. A newline in a token must never start another event.

## Solution

Provide a reusable encoder that converts a single typed chat event to a single UTF-8 server-sent event (SSE) frame.

## User Stories

1. As a client developer, I want the event name to match the stream event type so that I can dispatch each frame.
2. As a client developer, I want the complete event in the JSON payload so that I can recover the thread ID, type and data.
3. As a traveler, I want Portuguese text and emoji preserved so that I can read the original reply.
4. As a traveler, I want leading spaces, quotes and line breaks preserved so that fragments join correctly.
5. As a client developer, I want event-like text inside a token to stay inside that token so that it cannot signal completion.
6. As a client developer, I want concatenated frames to decode independently so that network chunk boundaries do not affect parsing.

## Implementation Decisions

- Encode start, status, token, done and error identically. Use the enum value for the event field and compact JSON for the entire StreamEvent in one data field.
- End each frame with a blank line. Return UTF-8 bytes. Keep framing independent of ChatService and HTTP routing.

## Testing Decisions

Exercise the public encoder with typed events and independently parse the bytes. Check each event name, the full JSON payload, Unicode, whitespace, embedded SSE syntax and two consecutive frames. Use the offline API unit suite for regression coverage.

## Out of Scope

HTTP routing, changes to the event schema or graph, and live provider calls.

## Further Notes

Issue #5 will consume this encoder in the streaming route.
