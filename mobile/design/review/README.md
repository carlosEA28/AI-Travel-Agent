# Route · Review of six Stitch screens

[Stitch reference](stitch-reference.png) · [Request to itinerary](01-assistant-explore-itinerary.png) · [Budget and changes](02-budget-review-trips.png)

**Put each action next to the information needed to take it.** Travelers should be able to speak or type as soon as they read the opening question. They should be able to decide on a museum visit without reopening Budget.

The Route name, light background, deep green, lime highlights, photographs and connected stops give the screens a common identity. The itinerary is the clearest expression of this idea. It connects time, place and action. In the original design, repeated cards made Explore and Trips look alike, even though one helps people choose and the other helps them resume a trip.

## From the first request to the daily schedule

![Voice and text entry, Recife and Salvador compared, and a daily schedule](01-assistant-explore-itinerary.png)

## From the budget to a decision

![Budget for two, a proposed museum visit and the option to resume the itinerary](02-budget-review-trips.png)

The middle screen previews a change. Only confirmation takes the estimate from R$ 4,240 to R$ 4,160. The amount left rises from R$ 560 to R$ 640, activities drop from R$ 400 to R$ 320 and free time starts at 3:30 PM.

## Findings from the original reference

P1 identifies substantial difficulty in the core flow, P2 an obstacle with a workaround and P3 a visual refinement. The screenshot showed no complete blocker.

| ID | Priority | Observation | Recommendation and purpose |
|---|---|---|---|
| F1 | P1 | A wide gap separates the question and input. Send outweighs Speak even with no text. | Put the input under the question. Feature Speak and show Send once there is content to send. |
| F2 | P1 | The review shows R$ 80 in savings but omits the revised total. | Include both times and prices, the new total and the amount left before Apply change. Travelers can decide without mental arithmetic. |
| F3 | P2 | Costs and reasons appear at different heights on tall cards. | Lead with one recommendation and align prices. Keep both totals and balances visible so the cost of choosing Salvador is clear. |
| F4 | P2 | Quoted copy in the itinerary looks like a sent message. | Give “Ask about Saturday” a microphone and put Edit by the stop. Distinguish a question from a change to a specific item. |
| F5 | P2 | The remaining budget is hard to spot and the footer repeats Back. | Lead with the amount left, align categories and offer “Find savings” as the next action. |
| F6 | P2 | Trips repeats the Explore card and buries Reopen in metadata. | Show trip status and a “Resume itinerary” button for quick access on the go. |
| F7 | P2 | English number formatting differed from the original Brazilian Portuguese brief. | Keep language and currency independent. The current English demo uses R$ 4,240. The earlier Brazilian locale used R$ 4.240. |
| F8 | P3 | Suggestions, choices and summaries share the same outlines. | Reserve borders for fields and choices. Use spacing and fine dividers for reading so editable items stand out. |

## Heuristic review · Impeccable Critique

| Criterion | Score | Visual evidence |
|---|---:|---|
| System status | 2/4 | The day is visible. An itinerary suggestion looks sent. |
| Travel vocabulary | 3/4 | Times, dates and places feel familiar. “Margin” takes interpretation. |
| User control | 3/4 | Keep and Apply are visible. Undo is absent. |
| Consistency | 3/4 | Palette and tabs are stable. Voice controls vary between screens. |
| Error prevention | 2/4 | The preview omits the revised total. |
| Recognition | 2/4 | Comparing balances requires recalling another screen. |
| Flexibility and efficiency | 3/4 | Shortcuts, day menu and two input methods. Voice is easy to miss. |
| Visual simplicity | 3/4 | Clear schedule, repetitive outlines elsewhere. |
| Error recovery | Unscored | No failure shown. |
| Help | Unscored | No contextual help shown. |
| **Partial total** | **21/32** | **Visual assessment of the original. This score does not measure task success.** |

The opening presents five competing actions across three suggestions, Speak and Send. Resuming a trip on the street depends on noticing Reopen. Couples sharing a spending limit need to know whether each amount covers both travelers.

## Refinement targets · UI UX Pro Max and Emil Design Engineering

- **Hierarchy.** Use 20-unit margins, 8 between controls, 16 between items and 24–32 between sections. Set Manrope at 34/40 for the question and 26/32 for titles. Use Public Sans at 17/25 for body, 14/20 for supporting text and 16/22 for actions. Use tabular figures.
- **Touch.** Allow 48 × 48 targets for Edit, Calendar, Speak and Close. Respond on contact with a tone change within 120 ms. Preserve the input area when switching between Speak and Send.
- **Voice.** Keep the opening waveform static. Start motion only during authorized recording with a listening label, Stop and Cancel. Allow transcript editing.
- **Review.** The original target was 240 ms to enter and 180 ms to exit. Allow interruption. Dismissal keeps the plan. Applying returns focus, preserves the day and offers Undo. Apply the final state immediately with reduced motion.
- **Follow-up.** Overlay the sheet on the actual itinerary without recomposing the background. Keep the route in Trips distinct from active audio. Review long names, enlarged text and the open keyboard.

## Limits

The original review covered a mobile screenshot. It could not establish actual target sizes, font fidelity, rendered contrast, screen reader behavior, gestures or latency. The boards above now show the English prototype with illustrative photos and fictional costs. See [Living Line](../directions/living-line.md) for visual specifications and the [prototype report](../prototype/polish-report.md) for later changes.
