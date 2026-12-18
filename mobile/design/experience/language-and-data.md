# Language, currency and sample trips

Use one interface language per screen. The proposed assistant replies in the language of the latest message without changing the interface. Language, origin and destination do not determine the currency. The English prototype uses BRL. The two prompt sets use US English with separate BRL and USD examples.

| Function | English copy |
|---|---|
| Tabs | Assistant · Explore · Trips |
| Opening | What trip do you have in mind? |
| Controls | Speak · Type · Stop · Send |
| Voice | Listening… · Transcribing… · Review your message |
| Recovery | I didn’t hear anything. Try again? |
| Missing origin | Where are you leaving from? |
| Plan ready | Request ready · Review details |
| Before execution | Searches haven’t started yet. |
| Choice | Choose destination · Save · Saved |
| Itinerary | Itinerary · Schedule · Map · Free time |
| Change | Current · Proposed · Apply change · Keep original |
| Cost | Estimated total for two |
| Budget | Amount left · Over budget · Pending |
| Connection | Offline · Retry |
| History | Drafts · Upcoming · Past · Saved |

## Demo trip

São Paulo to Recife, September 17–20, 2027. Friday through Monday covers three nights and four calendar days. Two travelers want a relaxed mix of beach and culture. Saturday the 18th is the detailed example. Show dates and nights explicitly. All times are local.

**All prices, schedules, hotels and terms are fictional.** Each column is an independent scenario. The amounts do not represent an exchange rate. Keep travelers, dates and included categories consistent within each comparison.

| Whole group | BRL | USD |
|---|---:|---:|
| Budget | R$ 4,800 | $1,000 |
| Round-trip flights | R$ 1,600 | $350 |
| Hotel for three nights | R$ 1,200 | $240 |
| Food | R$ 720 | $150 |
| Local transportation | R$ 320 | $60 |
| Activities | R$ 400 | $80 |
| **Estimate** | **R$ 4,240** | **$880** |
| **Amount left** | **R$ 560** | **$120** |
| Current walk, included in activities | R$ 180 | $35 |
| Suggested museum visit | R$ 100 | $20 |
| **Revised estimate** | **R$ 4,160** | **$865** |
| **Revised amount left** | **R$ 640** | **$135** |

On Saturday, a 2–3:30 PM museum visit could replace the 2–4 PM guided walk. Free time starts 30 minutes earlier. Transportation stays the same. The original schedule and estimate remain in effect until confirmation.

## Formatting and edge cases

- Use the selected locale. English examples include “Sep 17–20, 2027”, “2:30 PM”, “$1,200.50” and “BRL 1,200.50”. Brazilian conventions use day-first dates, 24-hour time and reversed numeric separators, as in “R$ 1.200,50”. Spell out currency names alongside BRL and USD in the picker.
- Changing the language preserves currency and amount. A new default currency applies only to new requests. Conversions require a rate, source and date. Without them, keep original prices in separate subtotals.
- Consider São José do Rio Preto, two-line hotel names, 1 and 12 travelers, 1 and 21 dates, zero matches and many matches. Never truncate prices, currency, times, party size or a primary action label. These are design cases. The standalone planner accepts 1–14 days and 1–20 travelers.
- Specify whether a total belongs to the trip or a category. Preserve “per person” and confirm the group budget before comparing it with a group estimate.
