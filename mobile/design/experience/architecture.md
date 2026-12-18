# Screens and journeys

“A hotel in Paris,” “I can spend up to R$ 4,800” and “Plan my whole weekend” start in the same field. The request determines the next question and the kind of result. First use requires no preference form.

## Navigation

Keep three persistent tabs with icons and labels. **Assistant** opens first. **Explore** allows direct discovery. **Trips** reopens a plan without scrolling through the conversation. Put Preferences in the main header. Preserve position, drafts and active trip across tabs.

Each trip has one context. Name the place and dates on detail screens. “Ask about Saturday” opens the same conversation with the day above the field. Back returns to the same spot on Saturday. “New trip” starts with empty preferences. Keep previous trips accessible when storage is available.

## Proposed screen map

| ID and screen | Entry | Reading order and primary action | Next |
|---|---|---|---|
| A1 · Assistant | Launch or new trip | Question, text field, Speak and editable examples. On return, offer the last trip above the examples | A2 or A3 |
| A2 · Voice | Speak from any context | State, transcript, Stop. Correct and Send | A3 or cancel |
| A3 · Conversation | Request or correction | Compact context, message, question or summary, fixed input | A4, D1, R1, V1, H1 or O1 |
| A4 · Trip details | Summary | Expand only the selected field among dates, origin, destination, travelers, budget and scope, interests, purpose, pace and lodging | Return with correction |
| D1 · Explore | Tab or suggestion | Editable constraints, reasons, group cost, alternatives and Save | D2 or T1 |
| D2 · Destination | City selection | Place, seasonal and personal fit, estimate details, caveats and Choose destination | A3 or R4 for a replacement |
| T1 · Trips | Tab | Show current work first, then drafts, upcoming, past and saved items | T2 or D2 |
| T2 · Overview | Selected trip | Next step, dates and budget, links to itinerary, flights, stays, budget and conversation | R1, V1, H1, O1 or A3 |
| R1 · Itinerary | Reply or T2 | Active day, schedule or map, transfers, free time and cost | R2 or R3 |
| R2 · Places and activities | Free time or Explore | Type, distance, duration, reason, cost and fit, including food and attractions | R3 |
| R3 · Stop details | Schedule, map or R2 | Local time, place, travel time to the next stop, cost, add, move or replace | R4 |
| R4 · Review change | Edit to an existing plan | Current, proposed, difference and conflicts. Apply or keep | Return to original day or screen |
| V1 / V2 · Flights | Specific request or T2 | Editable search, sort, filters, options, segments and baggage | Add to plan or R4 |
| H1 / H2 · Stays | Specific request or T2 | Filters, list/map, location, full price and terms | Add to plan or R4 |
| O1 / O2 · Budget | Budget check or T2 | Limit and scope, difference, categories, detail and alternatives | R4 or edit in A4 |
| P1 · Preferences | Header | Language, default currency for new trips and spoken replies | Previous tab |

On compact detail screens, give priority to primary actions over tabs. The visible Back control and native gesture return to the same place. Skip T2 when a request identifies the task directly.

## Four reference journeys

**Open destination** · A1 → A2 → A3 → D1 → D2. The traveler states a budget. Ask only for the departure city if it is missing. After choosing a city, the traveler can stop or request an itinerary. Saving an idea leaves the trip unchanged.

**Full plan** · A3 → A4 → T2 → R1. Show the organized request until results are available. Separate available results from pending ones. Show a complete total only when all relevant costs are known.

**Single task** · A1 → V1 → V2. A one-way trip needs no return field. A hotel-only request goes to H1 without requiring a flight. Restaurant searches need no airport, hotel or total budget.

**Change during a trip** · T1 → T2 → R1 → A2 → A3 → R4 → R1. “Replace Saturday’s walk with an indoor activity.” Confirmation changes times, cost and remaining budget together. Keeping the original preserves all three. If an appointment is fixed, offer another time first.

## Situations to cover

| Traveler | Decision the design must support |
|---|---|
| Solo and undecided | Start with timing and budget. Explain each option |
| Couple or family | State the group total and protect free time at a relaxed pace |
| Friends | Clarify group versus individual budget before calculating |
| Business traveler | Protect fixed appointments and show local time zones |
| Budget-conscious traveler | Explain time or convenience traded for savings |
| Looking for ideas | Save an idea without starting a trip or assuming dates |

**Success criterion** — From any result, travelers can identify their trip, explain what the estimate covers and change a detail by touch, voice or text without repeating everything else.
