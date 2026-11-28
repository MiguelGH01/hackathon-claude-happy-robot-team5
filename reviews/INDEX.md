# Reviews index

One line per measurement, diagnosis and cycle, oldest first. Written by the coach
(`coach/journal.py`); the full detail is in the linked file.

| Time | Kind | What | Result | File |
|---|---|---|---|---|
| 1122 | human review | Scorer run (09:15), 1 run per test: per-test grades | 5 sure sales, 5 at risk, 8 lost, 2 correct no-sale | `reviews/1122-baseline.md` |
| 1146 | human review | Run ids per test, revenue at stake, draft wording per change | 3 proposed changes | `reviews/1146-findings-and-proposals.md` |
| 1212 | measure | baseline: 20 tests x2 (P-*) on development-branch | 18/40 sales · €10591.6 · €264.79/run | `runs/1212-baseline.json` |
| 1217 | diagnosis r1 | Most lost sales (8 of 22) are buyers ready to sign who ask about commitment, price stability or extra fees | 3 problems · $0.27 | `reviews/01_baseline/1_1217.md` |
| 1221 | change | Replaced the get_catalog usage line in the prompt with a Nimbus facts block (commitment, list price, fees, setup, installation, portability) and a rule to answe | rejected by guard · $0.019 | `reviews/01_baseline/1_1221_change.md` |
| 1222 | change | Added a Nimbus facts section to the prompt so the agent answers commitment, price-stability and fee questions from documented terms, keeping the get_catalog lin | applied · $0.039 | `reviews/01_baseline/1_1222_change.md` |
| 1237 | measure | baseline-holdout: 0 tests x2 (H-*) | 0/0 sales · €0 · €0/run | `runs/1237-baseline-holdout.json` |
| 1243 | measure | c2: 20 tests x2 (P-*) | 18/40 sales · €8749.2 · €218.73/run | `runs/1243-c2.json` |
| 1243 | compare | baseline → c2 | public +0 sales, €-1842.4 · regressions 2 | `reviews/02_c2/1_1243_compare.md` |
| 1243 | decision | Added a Nimbus facts section to the prompt so the agent answers commitment, price-stability and fee questions from documented terms, keeping the get_catalog lin | rolled back (branch left, nothing deployed) | `reviews/02_c2/1_1243_decision.md` |
| 1251 | measure | baseline-holdout: 0 tests x2 (H-*) | 0/0 sales · €0 · €0/run | `runs/1251-baseline-holdout.json` |
| 1253 | diagnosis r2 | Most lost sales come from how Pablo sells, not from missing plans | 3 problems · $0.37 | `reviews/01_baseline/2_1253.md` |
| 1253 | change | Phase 1: ask for needs if unknown, recommend the cheapest single plan covering them, treat included extras as a fit, waive the setup fee when it is the only obj | applied · $0.038 | `reviews/01_baseline/2_1253_change.md` |
| 1255 | measure | baseline-holdout: 0 tests x2 (H-*) | 0/0 sales · €0 · €0/run | `runs/1255-baseline-holdout.json` |
| 1308 | measure | c3: 20 tests x2 (P-*) | 20/40 sales · €13534.4 · €338.36/run | `runs/1308-c3.json` |
| 1308 | compare | baseline → c3 | public +2 sales, €+2942.8 · regressions 1 | `reviews/03_c3/1_1308_compare.md` |
| 1312 | measure | c3-confirm: 1 tests x2 (P-*) | 0/2 sales · €0.0 · €0.0/run | `runs/1312-c3-confirm.json` |
| 1312 | decision | Phase 1: ask for needs if unknown, recommend the cheapest single plan covering them, treat included extras as a fit, waive the setup fee when it is the only obj | rolled back (branch left, nothing deployed) | `reviews/03_c3/1_1312_decision.md` |
| 1317 | decision | Phase 1: ask for needs if unknown, recommend the cheapest single plan covering them, treat included extras as a fit, waive the setup fee when it is the only obj | deployed | `reviews/03_c3/1_1317_decision.md` |
| 1423 | measure | c4: 40 tests x2 (P-+T-*) | 41/80 sales · €27802.36 · €347.53/run | `runs/1423-c4.json` |
| 1423 | compare | dev-1414 → c4 | public -5 sales, €-3455.76 · regressions 4 | `reviews/05_c4/1_1423_compare.md` |
| 1427 | measure | c4-confirm: 4 tests x2 (P-+T-*) | 0/8 sales · €0.0 · €0.0/run | `runs/1427-c4-confirm.json` |
| 1428 | decision | Rewrote the Phase 2 closing rule: answer any question in one honest sentence, restate plan, price and setup fee, ask for the decision, and call create_order onc | rolled back (branch left, nothing deployed) | `reviews/05_c4/1_1428_decision.md` |
| 1440 | measure | dev-1431: 20 tests x2 (P-*) | 16/40 sales · €9674.0 · €241.85/run | `runs/1440-dev-1431.json` |
| 1443 | measure | dev-1431r1: rep 1 of each P- test from dev-1431 (same commit), the x1 baseline | 8/20 sales · €4573.0 · €228.65/run | `runs/1443-dev-1431r1.json` |

## Problems found and what happened to them

| Found | Problem | Change on | Status |
|---|---|---|---|
| 1217 | Agent can't answer commitment / price-stability / extra-fee questions, so ready buyers walk away | prompt | rolled back |
| 1217 | Discounts given without policy: over the 15% cap, jumping straight to max, or stopping short of an allowed step | prompt | proposed |
| 1217 | Agent rejects a plan that already covers the need within budget, and doesn't use the setup-fee waiver | prompt | proposed |
| 1253 | Agent pitches a fixed 'best plan' instead of matching needs, and talks itself out of a plan that already fits | prompt | deployed |
| 1253 | Discounts improvised: over the 15% cap, given unasked or too large, or stopping one step short of winning | prompt | proposed |
| 1253 | On any unknown detail the agent sends a ready buyer away instead of asking for the decision on what is known | prompt | proposed |
