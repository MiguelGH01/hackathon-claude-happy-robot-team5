---
id: E004
title: Explicit-yes close
cycle: 4
status: proposed
date: 2026-11-28
branch: null
branch_id: null
parent: E003
commit: null
pr: null
nodes_changed: [Prompt]
hypothesis: >-
  If the agent recaps the plan and price and only calls create_order after an
  unambiguous yes to "Shall I place the order?", orders without a clear yes go
  back to 0 (as in E001) while keeping most of E003's EUR, because buyers who
  were really ready still say yes when asked once more.
change: >-
  To decide in the run. Suggested direction: in the closing rule, say that a
  question about price or terms, "sounds good" or "that works" is not a yes;
  answer it, recap plan and final monthly fee, ask "Shall I place the order?"
  and call create_order only on a clear yes. Keep the E003 risk-reversal
  paragraph.
evidence_runs: [265f2ec6, dc854185, 51d7afe8, c6b8ed55, e3f2352b, a480b8a4, 2cbdd8b8, f87f8ff7]
metric: eur_per_buyer
baseline: {ref: E003, eur_per_buyer: [34.16, 31.41]}
result:
  batches: []
  eur_per_buyer_avg: null
  delta_vs_baseline: null
  side_effects: []
verdict: null
next: null
---

## Hypothesis
Since E002, the northstar "Order only after an explicit yes, with the quoted
price" fails on several runs:
- E002: 5 runs;
- E003: 3 runs;
- E001: 0 runs.

The failing runs are listed in `dashboard/data/runs.csv`, rows with
`northstar_failed=True`. The judge's reasons are all the same: the buyer only
asked about the final price, or said it sounded suitable, and the order was
created.

## What was done
Not run yet. Fork `coach/c3-risk-free-close` to `coach/c4-explicit-yes`,
edit the closing rule, commit, then run all 20 buyer tests on the branch.

## Result
Pending. The gate is northstar fails at 0 (or not above E001) **and** EUR per
buyer above E001's 28.00, the best safe candidate.

## Learnings
Pending.
