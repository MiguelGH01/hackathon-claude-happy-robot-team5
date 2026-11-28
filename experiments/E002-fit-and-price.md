---
id: E002
title: Fitting offer and price ladder
cycle: 2
status: candidate
date: 2026-11-28
branch: coach/c2-fit-and-price
branch_id: 01a221b6-e48b-75d5-8df1-b070484d48a5
parent: E001
commit: 01a221b6-e48e-7e1b-85b9-d7146f457726
pr: 2
nodes_changed: [Prompt]
hypothesis: >-
  If the agent offers the smallest combination that covers the stated needs,
  answers objections with confidence and only discounts in small steps when
  price is the problem, fewer buyers are lost to over-budget or oversized
  offers, and fewer discounts are given away.
change: >-
  Recommend the smallest plan, plus only the extras asked for, that covers all
  stated needs. A plan with fewer lines plus an extra line is often the
  cheapest fit. Answer with confidence, with no guarantees nobody asked for. On
  a price objection, in this order: ask the budget, offer a cheaper fitting
  combination, waive the 1 Gb setup fee, then the smallest discount step
  (5/10/15%) with its 12-month commitment. Never discount when price is not the
  problem. Removed "do whatever it takes / best possible price".
evidence_runs: [cb02404e, 8fde654d, 2aaa8579]
metric: eur_per_buyer
baseline: {ref: E001, eur_per_buyer: [27.71, 28.29]}
result:
  batches:
    - {commit: 01a221b7-301e, at: "2026-11-28T10:33Z", buyers: 20, sold: 12, not_sold: 8, eur_per_buyer: 29.81, northstar_fails: 1}
    - {commit: 01a221b6-e48e, at: "2026-11-28T10:37Z", buyers: 20, sold: 11, not_sold: 9, eur_per_buyer: 28.56, northstar_fails: 4}
  eur_per_buyer_avg: 29.19
  delta_vs_baseline: 1.19
  side_effects:
    - 5 orders placed without an explicit yes (runs 265f2ec6, dc854185, 51d7afe8, c6b8ed55, e3f2352b); E001 had 0
    - discounts went down (1 order at 5% per batch, against 4 discounted orders including one at 20% in E001's second batch)
verdict: regression
next: >-
  Keep in-budget buyers who ask for a detail we have no data for (E003). The
  explicit-yes regression found here was only noticed later (E004).
---

## Hypothesis
Based on the transcripts of E001's first batch:
- a 1 Gb plan was offered to a buyer who needed 600 Mb and was over budget
  (cb02404e);
- a €104 offer within budget was lost after the agent said "I can't guarantee
  every competition" (8fde654d);
- a €42 plan was offered instead of the €37 fitting combination, then the
  discount jumped straight to 15% (2aaa8579).

## What was done
On branch `coach/c2-fit-and-price`: three edits in the Prompt.
- Phase 1: the smallest fitting combination.
- Phase 1: answer with confidence.
- Phase 2: the price ladder, replacing "do whatever it takes".

## Result
- 29.19 average, against 28.00: +1.19, within noise.
- The cheaper fitting combination now sells (FIB_300 + LINE_30 at €37).
- Discounts dropped.
- But 5 orders were created before a clear yes. The northstar "Order only
  after an explicit yes, with the quoted price" fails on them. Those orders
  are a cancel risk, so this EUR is probably overstated.

## Learnings
- Price discipline works: fewer and smaller discounts.
- Pushing harder toward the close ("ask for the decision", "order right
  away") makes the agent read "sounds good" or "is that the final price?" as
  a yes.
- The deploy gate must check northstar fails on every run, not on a sample.
  That's how this regression slipped through at first.
