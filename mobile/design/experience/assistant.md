# Conversation, voice and trust

## What the backend supports

These observations describe the local code at the time of the design study. The last column describes proposed interface behavior.

| Source | Observation | Design decision |
|---|---|---|
| [Overview](../../../backend/app/README.md) and [server](../../../backend/app/src/main.py) | The planner proposes work. The reviewed app did not expose planning over HTTP or run searches | End the current planning demonstration at “Request ready”. Results, voice and durable history are future scenarios |
| [Preferences and tasks](../../../backend/app/src/agents/planner/schemas.py) | Origin, destination, dates, duration, travelers, currency, budget scope, interests, lodging, purpose and pace are distinct | Show only supplied facts. “R$ 1,200 for a hotel” is a category limit. A business trip says nothing about pace |
| [Planning rules](../../../backend/app/src/agents/planner/prompt.py) and [validation](../../../backend/app/src/agents/planner/validation.py) | The planner distinguishes new trips, updates, cancellations and conflicts. Stating a limit alone does not request a budget check | Ask for the blocking detail. Offer “Check my budget” when appropriate. Never guess currency, year or destination |
| [Workflow](../../../backend/app/src/workflows/nodes.py) and [memory](../../../backend/app/src/memory/checkpointer.py) | Each turn receives history and the previous plan. It ends with clarification or a plan ready for execution. Memory was volatile | Use “One more detail” or “Request ready”. Avoid promises of permanent storage |
| [Dependencies](../../../backend/app/src/agents/planner/dependencies.py) | Destination, flight and stay searches may run independently. Itineraries and validation depend on selected inputs | Allow partial results. Mark unknown prices Pending and exclude them from any claim of a complete total |
| [Reply guidance](../../../backend/app/src/agents/response/prompt.py) and [graph](../../../backend/app/src/workflows/graph.py) | Guidance calls for short replies and change confirmation. The reviewed graph ended without speech synthesis | Follow that writing guidance. Spoken replies remain an option for the future |

The [manual test log](../../../backend/to_fix_planner.txt) suggests regression cases. Some appear in newer rules. Verify behavior before claiming support. Cross-destination discovery without an initial city, itinerary versioning and live currency exchange remain proposed capabilities.

## One request, two input methods

1. **Idle.** Make Your message and Speak equally visible. Insert dictation at the cursor while preserving the draft. Examples fill the field for review.
2. **First voice request.** Explain “Use your microphone to dictate a message. You can review it before sending.” Ask for permission then. On denial, offer Type and Open settings. Avoid repeated prompts. The standalone prototype simulates voice without microphone access.
3. **Listening.** Tap once to start and once to stop. Show a state label, timer, partial text when available and a 56-unit Stop action. Cancel restores the prior draft. Avoid press-and-hold. Interruptions and leaving the screen stop capture.
4. **Transcribing.** If speech ends before text arrives, replace the timer with “Transcribing…” and allow cancellation. End the recording indication.
5. **Review.** Show “Review your message” and editable text. Tapping a date or amount positions the cursor. Record again replaces only the new part. Send submits once. If no speech is detected, keep the draft and offer Try again or Type.
6. **Organizing.** Acknowledge submission and block duplicates. After 300 ms without a response, show “Organizing your request…”. Let travelers leave a long wait with context intact. On failure, say “I couldn’t send your message. Your draft is still here.” Offer Retry.
7. **Reply.** Ask one question or use up to three short sentences in the language of the latest message. Update only changed facts. Always keep text available. Optional playback offers Pause and Stop. Stop playback before microphone use. Never restart the microphone automatically.

Audio retention and processing depend on product decisions. Avoid promises about deletion, privacy or local processing until confirmed.

## When to ask for confirmation

| Request | Response |
|---|---|
| “I have 4,800 to spend.” | If currency blocks the task, ask “Which currency?” Clarify the scope if needed |
| “September 20–17, 2027.” | Keep both dates. “Your return is before your departure. Which date should change?” |
| “Actually, there are three of us.” | “There are three travelers now.” Keep the trip and flag existing estimates for review |
| “Remove the hotel.” | Remove the stay search. Resolve ambiguity before changing anything. Never imply a booking was canceled |
| “One way to Lisbon.” | Ask only for necessary missing details. Repeat “One way” in the summary because the reviewed model has no separate trip-type field |
| “I want another trip.” | Separate the previous trip. Start fresh unless the traveler explicitly asks to reuse dates, currency or lodging |
| “Hi” or an unrelated request | “I can help plan a trip. What do you have in mind?” Avoid starting an empty search |
| “Swap the tour for a museum.” | Compare the current and proposed events, show cost and time differences and wait for Apply change |

Confirm direct preference corrections briefly. Review changes that affect the schedule or projected spending. Closing the sheet keeps the current plan. After applying, return focus to the changed stop and offer Undo in the detail view too. Refresh stale comparisons before applying them.

## Limits to communicate

- Offline, show a previous copy only when one exists and label it with its date. Otherwise preserve the draft and offer Retry. Do not imply a search is running.
- With no matches, identify the limiting constraint. “Try other dates” retains the budget. Never raise it automatically.
- When a quote expires, withdraw the affordability verdict until refreshed. Display provider and timestamp only when received.
- Retry a failed task independently. Keep dependent proposals partial. Removing all tasks returns to open conversation.
