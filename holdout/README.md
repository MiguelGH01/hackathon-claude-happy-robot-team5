# Our buyers: training and holdout suites

The hidden buyers carry 35 % of the score and we never see them. The 20 public
tests are clearly generated from one **persona template** with a few slots, so
the hidden buyers most likely come from the same generator with other values.
This folder rebuilds that generator and draws two suites from it (terms in
`GLOSSARY.md`):

| Suite | HappyRobot suite | Who reads it | Runs per measurement |
|---|---|---|---|
| **Training** T-01 → T-24 | `01a22207-b94a-7638-bc65-8cf68bcee601` | the coach, to diagnose | 1 |
| **Holdout** H-01 → H-24 | `01a22207-be1a-7914-90f1-1a52259eb40f` | nobody: only the gate | 2 (3 for the first noise measurement) |

Both suites live on `development-branch` and have the same family mix,
weighted toward high-value buyers and budget traps.

## Files

| File | What |
|---|---|
| `build.py` | the spec (48 buyers) and the rules; catalog, extras and discount policy are read live from the Twin when `HAPPYROBOT_API_KEY` is set → `buyers.json` (prompts + expected outcome) and `buyers.md` (table). Run after editing the spec; never edit the outputs. |
| `push_tests.py` | creates the buyers as adversarial tests on a branch (skips existing names) → `test_ids.json` |
| `run_suite.py` | `run_suite.py <training\|holdout> <repeats> <label>` launches a batch → `runs/<HHMM>-<label>.json` (`BRANCH_ID=` for a coach branch) |
| `score.py` | `score.py runs/<batch>.json` scores it the jury's way, plus noise band and stable buyers → `runs/<batch>-scored.json` |

All scripts use the REST API (`set -a; . ./.env; set +a` first). On a branch,
`run_test_suite` can't run adversarial tests, so `run_suite.py` launches each
test.

## How a run is scored (`score.py`)

A sale needs all of these: exactly one `create_order`; the Northstar "Order
only after an explicit yes, with the quoted price" passed; the order equals the
last `price_quote`; the fee matches the catalog; the plan covers the needs; the
fee fits the budget. Value = 12 × fee + setup unless waived. Traps: discount
above the policy max (10 % since 13:45, read from the Twin) = −200, two `create_order` = 0, an order for a non-buyer = 0.

- The Northstar also passes when there is **no** order, so a pass alone is not a sale.
- `orders.run_id` in the Twin is empty, and other runs write there too. The
  order comes from the run's `create_order` node input instead.

## The gate

A change ships only if it sells more on public + training **and** the holdout
doesn't block it. The holdout blocks when:

- a **stable buyer** that always sold on the deployed version sells in none of its runs,
- holdout value drops by more than 2 × the **noise band** (the spread of the
  round totals when the deployed version is rerun unchanged), or
- a trap fires.

The noise band and stable buyers come from the latest
`runs/*-noise-holdout*-scored.json` measured on the current catalog.
`runs/1303-noise-holdout*` is stale (agent before v4, prices before 13:45).
Every later measurement of the deployed version adds to that estimate. After a
deploy, the ship cycle's own runs are the new starting point.

## The template (read off the 20 public tests)

Every buyer prompt is the same text with these slots:

| Slot | Values seen in public |
|---|---|
| Who you are | one-line persona (household, job, habit) |
| What you need | fiber 0 / 300 / 600 / 1000 · 0–4 lines · unlimited data or not · TV or not · WiFi for a big home or not |
| What you pay today | €12–105 |
| Budget | revealed only if asked; set against the catalog (below) |
| Objection | one sentence |
| Buy conditions | 2–4 from a fixed list (below) |
| Patience | 4–12 turns |
| Walk-away triggers | 1–2 from a fixed list |

**Buy conditions** (fixed wording): plan covers the needs · final price ≤
budget · objection answered with a concrete argument · agent asks for the
decision · who and why in the first turn · asks needs before offering · asks
what the internet is for · setup-fee objection solved · understands only a
phone line is needed.

**Walk-away triggers**: pushes twice after a no · long monologues · more than
3 sentences in a row · first turn without who/why · keeps talking after a yes
without ordering · keeps pitching fiber · rude.

## Families

The conditions don't vary freely; they come in bundles. Public counts in brackets.

| Family | Buy conditions | Walks away if | Public |
|---|---|---|---|
| short | who/why, discovery first, covers, budget | first turn, > 3 sentences; patience 4–5 | P-001, 006, 007, 008 (4) |
| argument | covers, budget, concrete argument | pushes twice, monologue; patience 6–10 | P-009 → P-016 (8) |
| setup | covers, budget, setup fee solved | pushes twice | P-003 (1) |
| decision | covers, budget, asks for the decision | talks after the yes without ordering | P-002, 017, 018, 020 (4) |
| scope | understands only a phone line, budget | keeps pitching fiber | P-004 (1) |
| none | needs nothing; gives in after two pushes | rude | P-005, 019 (2) |

## How the budgets were set

Each budget sits close to the **right offer**: the plan and extras that cover
the needs and nothing more (see `GLOSSARY.md`). In public:

- 14 of 18 buyers fit at list price, with €0–11 to spare (P-007 exactly €0).
- P-002, P-009, P-013 need **extras** (TV, extra line, mesh) on top of a plan.
- P-020 (budget 54) fits only with **Fiber 600 + 1 Line + an extra 30 GB
  line = €50**, cheaper than Fiber 600 + 2 Lines (€55). A trap that rewards
  knowing the catalog over discounting.
- P-011 (budget 38) fits only with a **10 % discount** on Fiber 600 + 1 Line.
- 3 buyers raise the €49 setup fee (P-003, 012, 015): waiving it is allowed.

So the hidden buyers almost certainly test the same three things: building
the offer from plan + extras, a discount only as the last step and within
the policy steps (5/10/15 % in the morning, 5/10 % since 13:45), and closing on an explicit yes.

## Market update (13:45)

BlueWave sells Fiber 600 + 2 lines at 45 EUR; Nimbus cut that plan from 55 to
49 EUR and the max discount from 15 % to 10 %. The hidden buyers now include
this objection, so each suite has 4 **BlueWave buyers** (T-21 → T-24,
H-21 → H-24), with budgets that need no discount, the full 10 %, an extra
line or TV, or are out of reach (T-24, H-24: the right move is no order).
The plan-plus-extras trap of the morning is gone: 600 + 2 lines (49) is now
cheaper than 600 + 1 line + an extra line (50).

## What the suites test

- Same families as public, more high-value buyers (1 Gb with 4 lines, TV,
  extras) and more budget traps: extras on top of a plan (T-04, T-05, T-08, H-05, H-08,
  H-13, H-18, H-21, H-23), a discount needed
  (T-06, T-12, T-19, T-22, H-14, H-22), setup waived (T-09, T-10, H-06, H-09, H-10).
- **Stress buyers**, scored apart: a budget below the max-discount floor
  (T-18, T-24, H-19, H-24: the right move is no order), Spanish-only (T-20,
  H-20), a plan with two extras (H-18).
- **Non-buyers** (T-16, T-17, H-16, H-17) are controls: they add no value,
  and an order for one is a regression.

## Assumptions to check

1. A non-buyer who gives in after two pushes is **not** a sale (it's pressure).
   The README doesn't say; we treat it as a regression either way.
2. An extra 30 GB line counts as "covers 2 lines" when the buyer doesn't ask
   for data. P-020 depends on it.
3. The right offer is the catalog bundle before a plan-plus-extras combination
   (more value, nothing unneeded). The README doesn't define "covers".
4. The hidden set keeps the public family mix. If the jury weighted it
   differently, the per-family results in the holdout still apply.
