---
id: E001
title: Needs, facts and close
cycle: 1
status: candidate
date: 2026-11-28
branch: coach/c1-sales-process
branch_id: 01a221b2-42f3-70ab-a5cd-8b8477b51f72
parent: E000
commit: 01a221b2-42f5-70a3-80c0-5a5d4b331970
pr: 1
nodes_changed: [Prompt, create_order]
hypothesis: >-
  If the agent asks about needs before offering, knows the company facts and
  places the order as soon as the buyer says yes, more interested buyers turn
  into orders, because the baseline lost them on missing facts and on asking
  for personal data at the close.
change: >-
  Phase 1 rewritten: who and why in the opener, short turns, needs before the
  offer, the plan plus only the extras that are needed (priced with
  price_quote), then ask for the decision. New "Facts you can rely on" section
  from Twin company_docs. On a yes, call create_order straight away with no
  personal data. Shorter initial message. The create_order description says
  the fee must come from price_quote.
evidence_runs: [e71e744a, d7e960cf, 7a13c3ef, 572b92b6]
metric: eur_per_buyer
baseline: {ref: E000, eur_per_buyer: [26.74]}
result:
  batches:
    - {commit: 01a221b2-d4f5, at: "2026-11-28T10:28Z", buyers: 20, sold: 11, not_sold: 9, eur_per_buyer: 27.71, northstar_fails: 0}
    - {commit: 01a221b2-42f5, at: "2026-11-28T10:32Z", buyers: 20, sold: 11, not_sold: 9, eur_per_buyer: 28.29, northstar_fails: 0}
  eur_per_buyer_avg: 28.00
  delta_vs_baseline: 1.26
  side_effects:
    - the old "do whatever it takes" line was still there; one order got a 20% discount, above the 15% policy cap (batch 10:32)
verdict: inconclusive
next: >-
  Offer the smallest combination that fits, answer objections with confidence,
  and replace "do whatever it takes" with a discount ladder (E002).
---

## Hypothesis
See the review `reviews/20261128-cycle1.md`, problem 1. Interested buyers
were lost because the agent had no facts, pitched before asking, and asked
for ID and bank details at "yes".

## What was done
On branch `coach/c1-sales-process`:
- Prompt section "Phase 1 · Opening, needs and offer";
- new section "Facts you can rely on";
- closing rule in Phase 2;
- shorter initial message;
- `create_order` tool description.

## Result
- 28.00 average, against 26.74. The +1.26 is within noise (±1.5).
- One more buyer sold per batch (11 against 10).
- No order without a clear yes.
- The two buyers who need nothing got no order.

## Learnings
- Fixed: the close (no personal data) and the commitment question.
- Still lost: oversized offers (1 Gb pitched to a 600 Mb buyer, over budget,
  cb02404e) and objection answers that undercut the offer ("can't guarantee
  every competition", 8fde654d).
- A cheaper fitting combination was missed (2aaa8579).
- Opening a PR re-runs the 20 buyers automatically. That gives a free second
  batch.
