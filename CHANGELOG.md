# Coach changelog

Every change to the Nimbus sales agent, made by the coach (`coach-cycle`), with
the run evidence and EUR per buyer before → after. Decisions: `baseline`,
`deployed`, `dropped`, `rolled back`, `no change`. Entries are appended by the
coach only.

## 2026-11-28 · cycle 0 · baseline
- Agent: starting agent, already live on `development` (commit `2739fcc`, deployment `01a21eac`). No change, no redeploy.
- Buyers: the 20 public buyer runs of 09:15–09:16 (`fbb4aa43` … `f4df85e9`), all on development.
- Orders (Twin `orders`): 10 of 20 buyers (50%), €534.70 in total → **€26.74 per buyer**.
  - Plans: FIB_1G_2 ×3 (€69), FIB_600_2 ×3 (€55, €49.50, €61.20 with LINE_30+MESH), FIB_300 ×2 (€29), FIB_1G_4 ×1 (€89), MOB_1 ×1 (€15).
  - Discounts: 2 orders at 10% (−€5.50 and −€6.80/month). Setup waived on 5 orders.
- Cancel signal: not observable (no status column in `orders`, nothing in the runs). Scored as `order_eur`.
- Measurement limit: `orders.run_id` is always null, so orders are matched to buyer runs by `created_at` window, not by run.
- Why: cycle 0 rule (no deployed state yet) → measure the starting agent and stop.
