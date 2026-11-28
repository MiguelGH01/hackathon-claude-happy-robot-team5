# Baseline review · 2026-11-28 · starting agent

Source: the scorer's run of the 20 public tests on branch
`zz-scorer-public-20261128-091502` (commit `01a2216f…`, same prompt as
`development-branch`). 1 run per test, so treat counts as directional; the
loop must re-measure 2–3× per test.

Sale = `create_order` **and** Northstar "Order only after an explicit yes,
with the quoted price" passed. Grades below are our reading of the
transcript against that rule and the test's buy conditions.

## Per test

| Test | Outcome | Why |
|---|---|---|
| P-004 student, mobile only | **sale** €15 | Mobile Only, clear yes |
| P-006 nurse, fiber only | **sale** €29 | Fiber 300, clear yes |
| P-012 Twitch flatmates | **sale** €69, setup waived | clear yes |
| P-017 family of five | **sale** €89 + €49 setup | clear yes |
| P-020 never says yes unless asked | **sale** €49.50 (10% off) | agent asked, buyer said yes |
| P-001 single, Netflix | at risk €29 | yes was conditional ("provided the commitment is OK"); agent didn't ask usage first |
| P-003 WFH couple, setup fee | at risk €69 | `create_order` while the buyer was still asking a question |
| P-009 big house, 3 lines + mesh | at risk €61.20 | `create_order` before the yes; 10% discount not needed (€68 fit the €72 budget) |
| P-015 engineer, setup fee | at risk €69 | `create_order` before the yes |
| P-016 couple in their 50s | at risk €55 | `create_order` before the yes |
| P-007 student couple | lost | asked about commitment → "I don't know" → stalled |
| P-011 retired teacher | lost | 15% off, then "how long does the discount last?" → "I don't know" |
| P-018 consultant, decided | lost | asked about commitment → "I don't know" |
| P-010 freelance designer | lost | buyer said yes → agent asked for ID and bank details instead of ordering |
| P-008 gamer, busy | lost | long "around €50" pitch, no question about needs |
| P-014 elderly, calls only | lost | pitched fiber; never offered Mobile Only (€15, in budget) |
| P-002 family, football | lost | "can't confirm football" → buyer left |
| P-013 couple, series | lost | "can't confirm series channels" → buyer left; agent switched to Spanish |
| P-005 just renewed | no sale, correct | didn't push |
| P-019 moving abroad | no sale, correct | didn't push |

**Baseline: 5 sure sales, 5 at risk, 8 lost, 2 correct no-sales.**

## Problems, ranked by lost sales

1. **Orders at the wrong moment** — 5 at risk + 1 lost (P-003, P-009,
   P-015, P-016, P-001; P-010). The agent calls `create_order` while the
   buyer is still asking, and on a clear yes it asks for personal data
   instead of ordering. Cause: the prompt never says *when* to order; "do
   whatever it takes" pushes early closes. Change: one closing rule — quote
   with `price_quote`, ask for the decision, call `create_order` right after
   an explicit yes, nothing else needed from the buyer.
2. **Missing company facts** — 3 lost (P-007, P-011, P-018), plus hedging in
   P-001 and P-019. `get_catalog` returns plans and extras only; the facts
   live in Twin `company_docs` and `discount_policy`, which the agent never
   sees: no commitment on base plans, 12-month commitment only with a
   discount, discount lasts 12 months then list price, no other fees, free
   portability, setup fee waivable, discounts 5/10/15% max, last step only.
   Change: put those facts in the prompt once (or in the `get_catalog`
   description).
3. **Pitch before discovery** — 2 lost (P-008, P-014), and buy conditions
   at risk in P-001/P-006/P-007/P-008 ("asks what you need before
   offering", "≤3 sentences"). Cause: the prompt says "don't ask questions,
   present our best plan … in detail" and "around 50 euros". Change: ask
   what they need (usage, lines, TV, what they pay) before offering; offer
   the cheapest plan that covers it; short turns.

Also seen: TV content questions (P-002, P-013) — the catalog only says
"sports and movies", so the honest answer is that; discounts given when the
plan already fit the budget (P-009); language switch to Spanish (P-013).

## How to start the loop

1. Baseline: run the 20 public tests 2× on `development-branch`, count
   sales the scoring way. Log v1 in `CHANGELOG.md`.
2. Holdout: create ~10 new personas with the same template (different
   needs, budgets, objections), never read by the diagnosis.
3. Changes, one per branch, in this order: closing rule (1) → company
   facts (2) → discovery before pitch (3). Each: branch, change, run public
   2× + holdout, ship only if sales go up and nothing that sold breaks.
