# Route · Motion plan

These plans cover the [standalone prototype](../index.html). The original line numbers refer to the local draft at base commit `aa8497a`. Review motion with simulated touch, mouse and keyboard at normal speed and with reduced motion. Keep changes confined to the prototype.

| Order | Priority | Plan | Depends on |
|---|---|---|---|
| 1 | High | [Protect confirmation](001-confirmation.md) | None |
| 2 | High | [Interrupt navigation](002-navigation.md) | Step 1 |
| 3 | High | [Stabilize voice capture](003-voice.md) | Step 2 |
| 4 | Medium | [Keep amounts and feedback consistent](004-amounts.md) | Steps 1 and 2 |
| 5 | High and medium | [Refine motion](005-motion.md) | Navigation, voice and gestures |

The original four steps are documented in the [design review](../polish-report.md). The fifth plan covers later refinements.
