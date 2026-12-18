---
name: "Linha Viva — AI Travel Agent"
description: "Cartographic light-mode design system inspired by urban transit route maps, with living green linework, Manrope display headings, and Public Sans conversational copy."
---

## Overview

**Linha Viva** is a calm, cartographic mobile design system for an AI travel agent in Brazilian Portuguese. Inspired by urban transit route maps, a crisp thin green line connects every stage of the journey: curving between an open origin circle and a solid destination dot next to the opening question, turning into a short wave while listening to voice, and connecting timed stops along the daily itinerary.

- **Audience:** Brazilian travelers planning short trips on iOS and Android (390 × 844 portrait).
- **Personality:** Direct, grounded, editorial, and unhurried.
- **Do's and Don'ts:**
  - **Do** use generous whitespace (`20px` page margins), `48px` minimum touch targets, `16px` corners on input fields, and `12px` corners on buttons.
  - **Do** preserve iOS/Android safe areas at top and bottom.
  - **Do** use `#DAF58C` with `#122F2B` text exclusively to highlight budget margins, savings, and schedule changes.
  - **Don't** use robots, mascots, AI sparkles, glowing effects, gradients, or excessive nested cards.

## Colors

The palette pairs a soft botanical paper ground (`#F5F8F2`) with crisp white surfaces (`#FFFFFF`), deep forest ink (`#122F2B`), muted sage support text (`#4E625C`), and deep transit teal (`#006457`) for primary actions. Lime highlight (`#DAF58C`) is reserved for positive changes and budget margins.

```yaml
colors:
  background: "#F5F8F2"
  on-background: "#122F2B"
  surface: "#FFFFFF"
  on-surface: "#122F2B"
  surface-muted: "#EFF2EC"
  on-surface-muted: "#4E625C"
  support: "#4E625C"
  primary: "#006457"
  on-primary: "#FFFFFF"
  primary-soft: "#E8F3EF"
  on-primary-soft: "#005046"
  highlight: "#DAF58C"
  on-highlight: "#122F2B"
  outline: "#D4DDD6"
  outline-strong: "#94B1AA"
  error: "#BA1A1A"
  on-error: "#FFFFFF"
```

## Typography

**Manrope** (700) anchors the opening question (`34px / 40px`) and screen headings (`26px / 32px`). **Public Sans** carries conversational messages (`17px / 25px`) and semibold action labels (`16px / 22px`).

```yaml
typography:
  display-question:
    fontFamily: "Manrope"
    fontSize: 34px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.5px
  display-question-mobile:
    fontFamily: "Manrope"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.5px
  headline-lg:
    fontFamily: "Manrope"
    fontSize: 26px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.3px
  title-md:
    fontFamily: "Manrope"
    fontSize: 20px
    fontWeight: 700
    lineHeight: 26px
    letterSpacing: -0.2px
  body-lg:
    fontFamily: "Public Sans"
    fontSize: 17px
    fontWeight: 400
    lineHeight: 25px
    letterSpacing: 0px
  body-md:
    fontFamily: "Public Sans"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  label-action:
    fontFamily: "Public Sans"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  label-sm:
    fontFamily: "Public Sans"
    fontSize: 13px
    fontWeight: 600
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

Mobile-first single-column portrait layout (`390 × 844`), with `20px` horizontal page margins, `48px` minimum touch targets for all buttons, tabs, and interactive rows, and `16px` / `24px` vertical rhythm.

```yaml
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  lg: 16px
  page: 20px
  xl: 24px
  2xl: 32px
  touch: 48px
```

## Elevation & Depth

Flat cartographic hierarchy using tonal contrast (`#F5F8F2` paper ground vs `#FFFFFF` surfaces) and `1px` hairline borders (`#D4DDD6`). No drop shadows, no backdrop blurs, and no gradients.

## Shapes

Input fields use `16px` corners (`rounded-field`). Primary and secondary buttons use `12px` corners (`rounded-button`). Highlight pills and bottom sheets use `9999px` and `24px` respectively.

```yaml
rounded:
  sm: 8px
  button: 12px
  field: 16px
  sheet: 24px
  full: 9999px
```

## Motion & Micro-interaction

Crisp, minimal transitions for state changes (`120ms`) and bottom-sheet entry (`240ms`), honoring `prefers-reduced-motion`. The green route line transitions smoothly into a short voice wave during active listening.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  sheet-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  sheet-exit:
    duration: 160ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Language:** Brazilian Portuguese (`pt-BR`), currency in `R$` with period thousands separator (`R$ 4.800`).
- **Tone:** Natural, concise, helpful travel partner without robotic clichés.
- **Capitalisation:** Sentence case on all headings, suggestions, and buttons.
- **Action Labels:** Clear verb phrases (`Falar`, `Enviar`, `Montar roteiro em Recife`, `Ver orçamento`, `Aplicar troca`, `Manter atual`, `Desfazer`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
