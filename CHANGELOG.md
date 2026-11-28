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

## 2026-11-28 10:32 · cycle 1 · deployed (awaiting PR approval)
- Agent: development `2739fcc` → branch `coach/c1-sales-process` commit `01a221b2-42f5`, PR #1 into `development-branch`.
- Problem: interested buyers lost because the agent lacked company facts, pitched before asking what they need, and asked for personal data at "yes" (4+ runs, ≥ €164).
- Evidence: e71e744a (commitment question: "can't check", €42 lost), d7e960cf (yes → asked ID/bank, €42 lost), 7a13c3ef (phone-only buyer pitched fiber), 572b92b6 (TV objection unanswered, €65 lost).
- Change: Prompt — Phase 1 rewritten (who/why opener, short turns, needs before offer, plan + only needed extras via price_quote, ask for the decision); new "Facts you can rely on" section from Twin `company_docs`; on yes call create_order immediately, no personal data. Initial message shortened. `create_order` description: trigger = yes to the quoted offer, fee from price_quote.
- Eval: northstar "Order only after an explicit yes, with the quoted price" — 0 fails on 20 runs.
- EUR per buyer: 26.74 → **27.71** (20 adversarial buyers on the branch, 10:28–10:30; 11 orders, €554.10). No-need buyers (P-005, P-019): no order.
- Why: gate passed (EUR > deployed, no eval regression, no trap order). Gain is small (< 1 average order), so the next cycle targets the remaining losses.
- Merge blocked: development requires a PR approval, and the coach may not approve its own PR. Waiting for a human approval of PR #1 (auto-deploys on merge).
