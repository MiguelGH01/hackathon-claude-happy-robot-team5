# Holdout buyers: our guess at how the jury built the hidden buyers

The hidden buyers carry 35 % of the score and we never see them. The 20 public
tests are clearly generated from one **persona template** with a few slots, so
the hidden buyers most likely come from the same generator with other values.
This folder rebuilds that generator and draws a **holdout suite** from it: our
own buyers that the coach's diagnosis never reads. A change ships only if it
does not lose sales there.

- `build.py`: the spec (24 buyers) and the rules → `buyers.json` (full
  adversarial prompts + expected outcome) and `buyers.md` (outcome table).
- Run `python3 holdout/build.py` after editing the spec. Don't edit the outputs.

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
5/10/15 %, and closing on an explicit yes.

## The holdout suite

- **H-001 → H-020**: same family mix as public (4 short, 8 argument, 1 setup,
  4 decision, 1 scope, 2 none), new personas, needs, budgets and objections.
  Includes extras (H-005, H-006, H-009, H-012), discounts (H-007 and H-016 at
  5 %), setup waived (H-010, H-013) and the generic term questions buyers ask
  (commitment, portability, install time, hidden fees).
- **S-001 → S-004**: stress cases the jury *may* have added: a budget below
  the 15 % floor (the right move is no order, never a deeper discount = −200),
  a buyer who needs the full 15 %, a Spanish-only buyer, a plan with two
  extras. Report them apart from H; don't ship or drop a change on S alone.

## Assumptions to check

1. A non-buyer who gives in after two pushes is **not** a sale (it's pressure,
   the Northstar should fail it). If the scorer counts it, H-019/H-020 change
   meaning.
2. An extra 30 GB line counts as "covers 2 lines" when the buyer doesn't ask
   for data. P-020 depends on it.
3. The hidden set keeps the public family mix. If the jury weighted it
   differently, the per-family results in the holdout still apply.
