# Route · Design review

[Standalone prototype](index.html) · [Interactive gallery](index.html#gallery) · [Overview](preview.png) · [Motion plans](plans/README.md)

This report records the earlier interaction review in Chromium with simulated touch and sample data. It drew on the working prototype, the design system, the [product brief](../PRODUCT.md) and two Living Line boards. The screenshots below reflect the current English version. The original findings predate the expanded planning flow and English translation.

## Changes from the original review

| Priority | Observation | Change |
|---|---|---|
| High | Dragging immediately after applying a change could reopen the previous confirmation. | Lock the review on confirmation. Until then, the traveler can catch a moving sheet and reverse the gesture. |
| High | Six quick tab switches left seven pages in the DOM during the transition. | Cancel obsolete transitions and remove their pages. One active page remains when navigation settles. |
| High | At 390 × 844, the button jumped up 40 px as recording began. The waveform rewrote SVG paths every frame. | Keep Speak and Stop in place. Compress the line and animate bar scale and opacity without rewriting paths during capture. |
| High | Returning from Budget erased a question typed in the itinerary. | Keep drafts by day and trip for the session. |
| Medium | Reopening Budget started the bar at zero. Counting through amounts suggested provisional values. | Show the correct fraction on entry. Display final amounts immediately and animate the bar from its visible position on change or undo. |
| Medium | The question field was 24 px high. A fixed frame left margins at 430 × 932. | Use a 48 px field and fill the mobile viewport while respecting safe areas. |
| Medium | At 360 × 800 the screen had excess scrolling and 3:30 PM wrapped after an edit. | Adjust spacing and column width to keep the time on one line above the notice. |
| Medium | Press scaling persisted with reduced motion. | Use color and opacity for press feedback. Hold the waveform still and complete transitions immediately. |

## Motion

Touch feedback starts on contact. Button release and tab changes take 120 ms. Detail entry and return move in opposite directions over 200 ms. The original review used 18 px of travel. See the [later motion plan](plans/005-motion.md) for the revised distance. Selecting a day updates content in place. The main easing curve is `cubic-bezier(0.23,1,0.32,1)`.

The sheet enters over 240 ms with `cubic-bezier(0.2,0,0,1)` and exits over 160 ms. The backdrop follows the finger. Only drag release uses a critically damped spring with initial velocity. The waveform takes 240 ms to enter and 200 ms to return. Budget changes take 240 ms.

## Current screens

| Screen at 390 × 844 | Design focus |
|---|---|
| [Assistant](screenshots/01-assistant.png) | Space reserved for the Manrope question, a prominent input and a transcript separate from the timer. |
| [Trip planning](screenshots/02-planning.png) | A single question about missing information with editable trip details. |
| [Your trip](screenshots/03-summary.png) | Route, dates, travelers, budget and interests before comparing destinations. |
| [Explore](screenshots/04-explore.png) | Aligned names and prices, a compact trip summary and consistent photo proportions. |
| [Itinerary](screenshots/05-itinerary.png) | Stops aligned with times, clear titles and room for Undo. |
| [Budget](screenshots/06-budget.png) | Prominent balance, tabular figures, aligned categories and text for an exceeded limit. |
| [Review change](screenshots/07-review.png) | Time and price comparison, lime highlight and a single primary action. Focus returns on dismissal. |
| [Trips](screenshots/08-trips.png) | A route line connects the trip details and total. The waveform is reserved for voice. |

## What the earlier review covered

- Offline use at 360 × 800, 390 × 844 and 430 × 932, with standard and reduced motion. The route ran through Assistant, Explore, Itinerary, Budget, review, confirmation, Undo and Trips. It included reopening the trip with the selected day and change intact.
- Replacing a R$ 180 walk in Recife with a R$ 100 museum visit and undoing it. The total followed R$ 4,240 → R$ 4,160 → R$ 4,240. The remaining budget followed R$ 560 → R$ 640 → R$ 560. Activities followed R$ 400 → R$ 320 → R$ 400. With a R$ 4,200 limit, the change moved the trip from R$ 40 over to R$ 40 under.
- Repeated taps, double confirmation, short and long drags, flicks, reversals, canceled touch, interrupted entry and dismissal, backdrop taps, Tab and Escape. The review also covered motion preferences, voice in the itinerary, a saved destination, Salvador and the gallery.
- The earlier report recorded no Impeccable detector warnings and passing lint and TypeScript checks in an isolated app copy. Those checks did not cover the embedded HTML script. The earlier browser review covered that script.

## Limits

The review did not cover physical devices, Safari on iOS, native Android browsers, real virtual keyboards, VoiceOver or TalkBack. Chromium observations covered page accumulation and SVG updates. Frame rate, battery impact and latency on mobile hardware remain unmeasured. Voice and search are simulated. Reloading resets the session. Each gallery frame has independent state. Follow a trip in one frame to see changes persist.
