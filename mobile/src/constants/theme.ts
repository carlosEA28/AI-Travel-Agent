/**
 * Linha Viva design tokens (design/DESIGN.md).
 * Cartographic light-mode system for the AI travel agent.
 * Background = botanical paper #F5F8F2, surfaces = white, ink = #122F2B,
 * primary transit teal = #006457, lime highlight = #DAF58C.
 * No gradients, no drop shadows, 1px hairline borders only.
 */

import { Platform } from 'react-native';

export const Colors = {
  light: {
    background: '#F5F8F2',      // paper ground
    onBackground: '#122F2B',    // ink
    surface: '#FFFFFF',
    onSurface: '#122F2B',
    surfaceMuted: '#EFF2EC',
    onSurfaceMuted: '#4E625C',  // sage support text
    support: '#4E625C',
    primary: '#006457',         // deep transit teal
    onPrimary: '#FFFFFF',
    primarySoft: '#E8F3EF',
    onPrimarySoft: '#005046',
    highlight: '#DAF58C',       // lime — budget margins & schedule changes
    onHighlight: '#122F2B',
    outline: '#D4DDD6',         // 1px hairline
    outlineStrong: '#94B1AA',
    error: '#BA1A1A',
    onError: '#FFFFFF',
  },
  dark: {
    background: '#0B1410',
    onBackground: '#FFFFFF',
    surface: '#141E1A',
    onSurface: '#FFFFFF',
    surfaceMuted: '#1A2924',
    onSurfaceMuted: '#8FA89F',
    support: '#8FA89F',
    primary: '#6FBFA8',
    onPrimary: '#00201C',
    primarySoft: '#1B332F',
    onPrimarySoft: '#9FD6C4',
    highlight: '#DAF58C',
    onHighlight: '#001410',
    outline: '#2A3C36',
    outlineStrong: '#4E625C',
    error: '#BA1A1A',
    onError: '#FFFFFF',
  },
} as const;

export type ThemeColor = keyof typeof Colors.light & keyof typeof Colors.dark;

export const Fonts = Platform.select({
  ios: {
    sans: 'system-ui',
    serif: 'ui-serif',
    rounded: 'ui-rounded',
    mono: 'ui-monospace',
  },
  default: {
    sans: 'sans-serif',
    serif: 'serif',
    rounded: 'sans-serif',
    mono: 'monospace',
  },
  web: {
    sans: 'var(--font-display)',
    serif: 'var(--font-serif)',
    rounded: 'var(--font-rounded)',
    mono: 'var(--font-mono)',
  },
});

export const Spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  page: 20,
  xl: 24,
  '2xl': 32,
  touch: 48,
} as const;

export const Radius = {
  sm: 8,
  button: 12,
  field: 16,
  sheet: 24,
  full: 9999,
} as const;

export const Motion = {
  stateChange: 120,      // ms — crisp state transitions
  sheetEnter: 240,       // ms — bottom sheet entry
  sheetExit: 160,        // ms — bottom sheet exit
  voiceCompress: 240,    // ms — route line → voice wave
  easeOut: 'cubic-bezier(0.23, 1, 0.32, 1)',
  sheetEnterEase: 'cubic-bezier(0.2, 0, 0, 1)',
  sheetExitEase: 'cubic-bezier(0.3, 0, 1, 1)',
} as const;

export const BottomTabInset = Platform.select({ ios: 50, android: 80 }) ?? 0;
export const MaxContentWidth = 800;
