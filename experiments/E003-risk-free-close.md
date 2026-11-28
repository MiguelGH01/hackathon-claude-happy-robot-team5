---
id: E003
title: Risk-free close
cycle: 3
status: candidate
date: 2026-11-28
branch: coach/c3-risk-free-close
branch_id: 01a221ba-c7e1-7ed0-acfe-57ce9a536e33
parent: E002
commit: 01a221ba-c7e4-7c18-ab24-b433c0066dd1
pr: 3
nodes_changed: [Prompt]
hypothesis: >-
  If the agent answers a question about a detail we have no data for with what
  we do know, then removes the risk with a true fact (base plans have no
  commitment), fitting offers within budget stop being lost at the last
  objection.
change: >-
  When the buyer asks for a detail the agent doesn't have (a channel list,
  football competitions, a ping figure), never stop at "I can't confirm": say
  what we know that answers the concern, say that base plans have no
  commitment and can be left at any time without penalty, then ask again.
  Present extras included in a plan as included at no extra cost. Turns are
  capped at three sentences.
evidence_runs: [7d327ab6, 3357c3fd, f3e5a1fc]
metric: eur_per_buyer
baseline: {ref: E002, eur_per_buyer: [29.81, 28.56]}
result:
  batches:
    - {commit: 01a221bb-1e72, at: "2026-11-28T10:40Z", buyers: 20, sold: 13, not_sold: 7, eur_per_buyer: 34.16, northstar_fails: 2}
    - {commit: 01a221ba-c7e4, at: "2026-11-28T10:42Z", buyers: 20, sold: 12, not_sold: 8, eur_per_buyer: 31.41, northstar_fails: 1}
  eur_per_buyer_avg: 32.79
  delta_vs_baseline: 3.60
  side_effects:
    - 3 orders placed without an explicit yes (runs a480b8a4, 2cbdd8b8, f87f8ff7); inherited from E002
    - second batch had 2 discounted orders (max 10%)
verdict: regression
next: >-
  Restore an explicit-yes close on top of E003 without losing its EUR gain (E004).
---

## Hypothesis
In E002's first batch, three fitting offers within budget were lost at the
last objection, a question about a detail we have no data for:
- 7d327ab6: football competitions, €104 offer;
- 3357c3fd: series channels, €65 offer;
- f3e5a1fc: ping figure, €69 already accepted on price.

## What was done
On branch `coach/c3-risk-free-close`: one paragraph added after "If they want
something we don't sell…" in Phase 1, and the turn-length rule tightened to
three sentences.

## Result
- 32.79 average, against 29.19: +3.60. That's above noise, and both batches
  beat every earlier batch.
- Up to 13 of 20 buyers sold.
- The two buyers who need nothing still got no order, so the "no commitment"
  argument didn't create orders that would be cancelled.
- The explicit-yes regression from E002 is still there: 3 runs.

## Learnings
- Risk reversal with a true fact works, and generalises: it doesn't depend on
  the specific detail asked for.
- The highest EUR so far, but not safe to deploy until the explicit-yes
  failures are fixed.
- Still lost: a football family (TV objection, €99) and a series couple
  (€65), plus a buyer who is careful with money.
