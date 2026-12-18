# 002 · Interrupt navigation

Base `aa8497a` · High priority · Continuity · index.html, lines 488–508 and 720–752.

With `out.onfinish=()=>last.remove()`, six taps in a single frame left seven pages mounted. Returning from Budget also cleared the draft question.

1. Keep the active page and at most one outgoing page. Cancel previous animations, preserve the visible state and remove the outgoing page reliably.
2. Use 120 ms for tabs and 200 ms for details. Reverse along the same axis with `cubic-bezier(0.23,1,0.32,1)`. Change dates in place. Save the selected day and draft for each trip.
3. Skip translation and scaling for keyboard use and reduced motion. Keep selection contrast clear.

Cover six immediate switches, reversal, Escape and a draft entered before navigation. Add no routes or libraries.
