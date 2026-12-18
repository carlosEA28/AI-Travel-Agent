/**
 * prefers-reduced-motion for React Native.
 *
 * React Native does not expose this media query natively today, so the value
 * defaults to false. It can be flipped by the user's motion preference in a
 * future settings screen, or exposed via a native module when needed.
 * Components honour it by dropping position movement (keeping opacity/colour
 * transitions that aid comprehension) — never removing all feedback.
 */

export function useReducedMotion(): boolean {
  return Boolean(globalThis.__reducedMotion__);
}

export function setReducedMotion(enabled: boolean) {
  globalThis.__reducedMotion__ = enabled;
}
