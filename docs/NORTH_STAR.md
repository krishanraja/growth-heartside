# North Star

Status: Current
Owner: Krish Raja
Last verified: 2026-12-25

> By 29 March 2027, organic posts sell more Heartside gifts than paid ads ever have, and every winning format was found by this engine and approved by Krish in one press.

Set by Krish on 18 October 2026. It is not reached yet. It is what every session in this repository works toward.

This repository serves [Heartside's North Star](https://github.com/krishanraja/heartside/blob/main/docs/NORTH_STAR.md). The lines above are this repository's part of it.

Serves: the goal "He owns a group of companies built to last for generations", which is one of Krish's goals (they are kept in ai-harness `state/goals.yaml`). It finds buyers for Heartside, a shop that sells gifts for dog owners and is one of Krish's four smaller products, which have to run by themselves. The goal comes from this line of his Ikigai, which is his written purpose, in his own words: "What the company is worth, sold or held."

Job: find buyers for Heartside through posts, with no paid adverts.

## The number

**Heartside net sales attributed to organic posts, trailing 4 weeks, with $0 of paid ads behind them**: $50,000 by 29 March 2027, on a front-loaded weekly ladder. Checkpoints: 25 Jan 2027: $3,043; 1 Mar 2027: $16,757; 29 Mar 2027: $50,000.

Raised from $25,000 by Krish on 10 Nov 2026, on his review board (`decision-north-star-50k`, Yes), to match the Sprint 120 plan's $50,000 by Christmas (`docs/plans/2026-11-10-sprint-120.md`). The weeks already past keep their original targets.

```yaml north-star-metric
metric: "Heartside net sales attributed to organic posts, trailing 4 weeks, with $0 of paid ads behind them"
unit: USD
direction: up
target: 50000
deadline: 2027-03-29
ladder_shape: front-loaded
source: "Shopify orders with organic attribution (UTM and discount codes from this engine)"
status: active
ladder:
  - [2026-10-26, 200]
  - [2026-11-02, 728]
  - [2026-11-09, 1417]
  - [2026-11-16, 4862]
  - [2026-11-23, 7782]
  - [2026-11-30, 11906]
  - [2026-12-07, 17626]
  - [2026-12-14, 25436]
  - [2026-12-21, 35966]
  - [2026-12-28, 200]
  - [2027-01-04, 654]
  - [2027-01-11, 1205]
  - [2027-01-18, 1976]
  - [2027-01-25, 3043]
  - [2027-02-01, 4494]
  - [2027-02-08, 6440]
  - [2027-02-15, 9016]
  - [2027-02-22, 12387]
  - [2027-03-01, 16757]
  - [2027-03-08, 22372]
  - [2027-03-15, 29531]
  - [2027-03-22, 38595]
  - [2027-03-29, 50000]
```

Missed date: 28 December 2026. On 25 December the last reading was $0 in the four weeks to 21 December 2026, with the store paused. The number keeps its size and the date moves 13 weeks on, to 29 March 2027 (Ruling, Krish, 2026-12-25: "Keep it, new date"). The weekly steps start again on 28 December 2026, and the weeks already past keep their old targets. The sentence at the top keeps his words of 18 October, and its date moved from 31 December 2026 to 29 March 2027 (Ruling, Krish, 2026-12-26: "Yes").

Urgency (U1 to U5) is worked out every week from where the number stands against that week's target, by [the harness contract](https://github.com/krishanraja/ai-harness/blob/main/contract/north-star-metric.md). Set by Krish on 23 October 2026.

## How to use it

- Read it before any work, every session.
- Before you start, say which part of it the task moves. If the task moves nothing toward it, say so first and let Krish decide.
- Prefer the work that moves it furthest, and close each session by noting what moved.
- Only Krish changes this file. Record his ruling in the commit body as `Ruling (Krish, YYYY-MM-DD): ...`.
- When it is reached, say so and ask Krish for the next one.
