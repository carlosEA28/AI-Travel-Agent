# Route · Mobile design

[Open the prototype](prototype/index.html) · [View all eight screens](prototype/preview.png) · [Run locally](../README.md#run-the-interactive-prototype)

Start with **[Living Line](directions/living-line.md)**. Type “Plan a 4-day trip” or speak a request. The assistant asks for missing details and lets you review them before choosing a destination. Pick Recife to explore the schedule and see how switching one activity changes the budget.

![The eight screens of the English trip planner](prototype/preview.png)

## Visual directions

[Compare the three directions](directions/README.md) or start a project with one of the English Google Stitch prompts.

| Direction | What to evaluate | BRL example | USD example |
|---|---|---|---|
| [A · Living Line](directions/living-line.md) | Continuity between conversation and itinerary | [Open](stitch/directions/a-living-line.brl.md) | [Open](stitch/directions/a-living-line.usd.md) |
| [B · Travel Journal](directions/travel-journal.md) | Discovery through photography and writing | [Open](stitch/directions/b-travel-journal.brl.md) | [Open](stitch/directions/b-travel-journal.usd.md) |
| [C · Departures Board](directions/departures-board.md) | Comparing time and cost at a glance | [Open](stitch/directions/c-departures-board.brl.md) | [Open](stitch/directions/c-departures-board.usd.md) |

## Product and interaction

1. [Audience, goals and product scope](PRODUCT.md)
2. [Market research, references and design decisions](research/market.md)
3. [Screen architecture and journeys](experience/architecture.md)
4. [Voice, text, clarifying questions and planner behavior](experience/assistant.md)
5. [Language, currency and sample trips](experience/language-and-data.md)
6. [Initial prototype prompt](stitch/00-initial-prototype.md) and [60 Stitch prompts by direction, feature and currency](stitch/README.md)

## Design review

- [Stitch critique and comparison boards](review/README.md)
- [Motion plans](prototype/plans/README.md)
- [Interaction review and individual screenshots](prototype/polish-report.md)

The standalone prototype uses US English and fictional prices in Brazilian reais. The reviewed backend planner stops at a clarification or a structured request. Voice, search results, prices, itinerary changes and trip history are simulated locally. The demo makes no live requests or bookings.
