# 003 · Stabilize voice capture

Base `aa8497a` · High priority · Performance · index.html, lines 531–588.

Calling `b.setAttribute('d', …)` every frame rewrites the paths. The control also moves when two lines of copy become one.

1. Reserve two lines and space for partial transcripts. Keep Stop in place. Use a stable SVG with bars that change scale and opacity. Interpolate endpoints over 240 ms on entry and 200 ms on exit.
2. Update the timer once per second and copy only when it changes. Cancel work on exit and prevent concurrent animation restarts.
3. Keep a static indicator with reduced motion. Check positions at the start, during recording and after cancellation, including rapid sequences.

Keep the microphone simulated and avoid new dependencies.
