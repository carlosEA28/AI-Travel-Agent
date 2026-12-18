# 001 · Protect confirmation

Base `aa8497a` · High priority · Gestures · index.html, lines 629–694 and 715–718.

With `if(!closing){closeSheet();swap()}`, a drag can reopen a review after the change takes effect. Separate reversible dismissal from the final close after confirmation.

1. Block additional submissions after the first tap. Return focus to the stop or budget button.
2. Keep the sheet under the finger and match backdrop opacity to its position. Allow the user to catch the moving sheet before confirmation. Measure height outside the gesture. Use initial velocity and a critically damped spring only on release.
3. Enter in 240 ms with `cubic-bezier(0.2,0,0,1)` and exit in 160 ms. When switching sheets, replace content in place.

Cover short and long drags, a flick, a reversal and an attempted drag after confirmation. The amount should change once. Keep the work in the prototype without new dependencies.
