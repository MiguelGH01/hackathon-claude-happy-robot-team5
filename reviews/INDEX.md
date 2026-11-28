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

## Problems found and what happened to them

| Found | Problem | Change on | Status |
|---|---|---|---|
| 1217 | Agent can't answer commitment / price-stability / extra-fee questions, so ready buyers walk away | prompt | rolled back |
| 1217 | Discounts given without policy: over the 15% cap, jumping straight to max, or stopping short of an allowed step | prompt | proposed |
| 1217 | Agent rejects a plan that already covers the need within budget, and doesn't use the setup-fee waiver | prompt | proposed |
