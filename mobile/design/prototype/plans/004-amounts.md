# 004 · Keep amounts and feedback consistent

Base `aa8497a` · Medium priority · Visual feedback · index.html, lines 24–26, 509–530 and 618–627.

The bar starts at zero when Budget reopens. Near `const now=total(),limit=city.limit` the label can appear before the number finishes changing. Repeating an action restarts the notice.

1. Open each screen at its current value. Animate real changes only, with a 240 ms ease-out. Avoid intermediate counts. If the user taps Undo during an update, continue from the current bar position.
2. Use reversible opacity transitions and short movement for notices. Standardize tap feedback at 120 ms. Disable scale for keyboard use and reduced motion.
3. Check the trip total (4,240 → 4,160 → 4,240), remaining budget (560 → 640 → 560), activities (400 → 320 → 400) and crossing the limit. Include reopening the trip and a 360 px viewport.

Keep existing business rules and dependencies.
