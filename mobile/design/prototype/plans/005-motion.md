# 005 · Route motion

## Problem
In design/prototype/index.html, show() fades each tab from .7 and moves the full page on detail navigation, including the back control. The live SVG restarts a 120 ms transition every frame. release() can use a stale velocity after a pause.

## Target
1. High · Frequent navigation. Keep the back control stationary between plan and budget. Use a 120 ms tab transition over 6 px in tab order and 200 ms over 20 px for detail content. Use cubic-bezier(.23,1,.32,1). Keep day selection immediate.
2. High · Voice. Use a 240 ms amplitude ramp inside paintSignal and retain the 200 ms return. Avoid CSS transform interpolation during live sampling.
3. Medium · Gestures. Expire velocity after 85 ms. Cancelled gestures return to rest without artificial momentum.

## Verification
Test rapid tab reversal, detail navigation, voice, held drags and undo in the standalone HTML. Preserve keyboard and reduced motion bypasses. No packages or app changes.
