---
id: E000
title: Starting agent baseline
cycle: 0
status: deployed
date: 2026-11-28
branch: development-branch
branch_id: 01a21e9b-6fcf-79ca-ae62-ea888eb2941f
parent: null
commit: 01a21e9b-7123-76d7-8b0e-d140d2739fcc
pr: null
nodes_changed: []
hypothesis: >-
  Measurement only: the EUR per buyer of the starting agent, which every later
  experiment must beat.
change: >-
  None. The agent as the organizers set it up: Prompt "Nimbus Telecom · outbound
  sales" with the tools get_catalog, price_quote and create_order.
evidence_runs: [d7e960cf, e71e744a, 7a13c3ef, 572b92b6, f4df85e9]
metric: eur_per_buyer
baseline: null
result:
  batches:
    - {commit: 01a2216f-cbac, at: "2026-11-28T09:15Z", buyers: 20, sold: 10, not_sold: 10, eur_per_buyer: 26.74, northstar_fails: 0}
  eur_per_buyer_avg: 26.74
  delta_vs_baseline: null
  side_effects:
    - 2 of 10 orders got a 10% discount
verdict: kept
next: >-
  Teach the agent the company facts, ask about needs before offering, and close
  on a yes without asking for personal data (E001).
---

## Hypothesis
None. This is the reference measurement of what is live on `development`.

## What was done
- Read the 20 public buyer runs of 09:15 and the Twin `orders` table:
  10 orders, €534.70.
- Found the business rules in Twin:
  - `company_docs`: commitment, setup fee and portability;
  - `discount_policy`: 5/10/15% steps, 15% max, a reason and a 12-month
    commitment required.

## Result
€26.74 per buyer, with 10 of 20 buyers sold.

Caveats:
- These 20 runs were started by the organizers, not from the buyer tests, so
  the collector can't tell which buyer each run was. An order from one of the
  two buyers who need nothing would count as kept here, so 26.74 may be
  slightly high.
- `commit` above is the deployed commit (`2739fcc`). The batch row shows the
  commit id the platform recorded for the run (`01a2216f-cbac`).

## Learnings
- A clear yes was lost because the agent asked for ID and bank details (d7e960cf).
- "Is there a commitment?" went unanswered: the facts are in Twin, but the
  prompt never gets them (e71e744a).
- A buyer who only wanted a phone line was pitched fiber, and the mobile-only
  plan was never offered (7a13c3ef).
- A TV objection got no concrete answer, losing a €65 offer that was within
  budget (572b92b6).
- The prompt invents an offer: "around €50, unlimited data, several lines".
- A buyer who needs nothing correctly left without an order (f4df85e9). Keep
  that behaviour.
- `orders.run_id` is always null. Measure per run from the agent transcript
  (`dashboard/collect.py`), not from the orders table.
