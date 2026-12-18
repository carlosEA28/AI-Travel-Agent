# Interface research · From conversation to a decision

**Keep voice and text available throughout a trip.** Show how each proposed change affects both the plan and its cost. Make the itinerary accessible outside the conversation, with a short path back to the request that prompted the change.

How can someone go from “I want a beach vacation on a budget” to “I only want to change Saturday’s tour” without losing earlier choices?

| Observation | Source and method | Design decision |
|---|---|---|
| The opening pairs an open question with examples of different goals, including travel without a destination. | [Layla](https://layla.ai/) · public landing page | Offer three editable examples on first use. Let people skip them and speak. |
| The itinerary and map organize stops by day or category. Distance, time and expenses belong to the plan. | [Wanderlog](https://wanderlog.com/plan-a-trip) · official description | Keep Saturday and its selected stop when switching between schedule and map. Include the tour cost in its details. |
| Sorting by lowest price can reveal trade-offs such as changing airports. | [Google Flights](https://blog.google/products-and-platforms/products/search/google-flights-cheapest-tab/) · product announcement | Show duration and stops next to price. Quantify the extra time on the cheaper option. |
| People can correct a transcript before sending and review a suggested edit before replacing the original. | [ChatGPT dictation](https://help.openai.com/en/articles/12168547-voice-dictation-faq) and [Google Docs suggestions](https://support.google.com/docs/answer/6033474?co=GENIE.Platform%3DAndroid&hl=en) · product documentation | Allow two separate decisions. Correct “four hundred” before sending. Review the tour change once there is a proposal. |
| The reviewed sheet uses a 24-unit handle area, sizes to content and disables drag-to-dismiss by default. | [Bottom Sheet constants](https://raw.githubusercontent.com/gorhom/react-native-bottom-sheet/master/src/components/bottomSheet/constants.ts) · public source code | Give Close a 48-unit target. Expand to full screen for a keyboard or large type. Treat the handle as a visual cue. |
| Android recommends 48 dp targets, text contrast and gesture alternatives. The dialog pattern contains and restores focus. | [Android Design](https://developer.android.com/design/ui/mobile/guides/foundations/accessibility) and [W3C APG](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) · guidelines | Offer Move for each stop. Keep focus in the review, allow cancellation and return to the originating item. |

## Scope

A community feed would take space away from the first request. Requiring a map would force a destination choice before discovery. A purchase button would imply a booking capability that the product has yet to demonstrate.

The study drew on public pages, open source code and vendor documentation. Google Flights redirected the research session to an unsupported-browser page, so the sorting analysis uses Google’s announcement. The study did not include submitted requests, signed-in access, native motion measurements or traveler interviews. Layout values, feedback timing and aesthetic preferences remain proposals.

## Design methods

- [UI Research](https://github.com/emilkowalski/skills/blob/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/ui-research/SKILL.md) guided the comparison and the distinction between evidence and recommendations.
- [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/b8120d26abb98dd435d8fdc47f780e44475b357b) informed the density of flight comparisons and editorial layouts. Travel, aviation, typography and touch references informed scale, drag alternatives and type pairings. Animated gradients and scroll-dependent storytelling would make schedules harder to scan.
- [Impeccable Shape](https://github.com/pbakaus/impeccable/blob/71fe3b32d1ecbef3dd3bc081d559de5b2d584f37/.agents/skills/impeccable/reference/shape.md) guided discovery questions, product analysis and the three compositions. The brief covered speech, typing, two languages and two currencies. The research phase ended at the specification.
