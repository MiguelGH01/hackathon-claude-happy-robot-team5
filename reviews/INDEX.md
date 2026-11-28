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
| 1446 | diagnosis r1 | Of 12 lost runs, 2 are correct no-sales (P-005, P-019) | 3 problems · $0.28 | `reviews/06_dev-1431r1/1_1446.md` |
| 1446 | change | create_order tool description now requires an explicit yes at the last quoted plan and price; recap questions are answered first, then the agent asks 'Shall I p | applied · $0.032 | `reviews/06_dev-1431r1/1_1446_change.md` |
| 1446 | change | Added a Nimbus terms section (commitment, fees, month-13 price, portability) answered only when asked, plus a rule for unknown details; removed 'let them decide | applied · $0.050 | `reviews/06_dev-1431r1/1_1446_change-p1.md` |
| 1453 | measure | c5: 20 tests x1 (P-*) | 4/20 sales · €3361.0 · €168.05/run | `runs/1453-c5.json` |
| 1457 | measure | c4: 20 tests x1 (P-*) | 10/20 sales · €5905.0 · €295.25/run | `runs/1457-c4.json` |
| 1457 | compare | dev-1431r1 → c4 | public +2 sales, €+1332.0 · regressions 1 | `reviews/05_c4/1_1457_compare.md` |
| 1459 | measure | c4-confirm: 1 tests x1 (P-*) | 0/1 sales · €0.0 · €0.0/run | `runs/1459-c4-confirm.json` |
| 1459 | decision | Added a Nimbus terms section (commitment, fees, month-13 price, portability) answered only when asked, plus a rule for unknown details; removed 'let them decide | deployed | `reviews/05_c4/1_1459_decision.md` |
| 1459 | flush | c5 (Order placed on a recap question instead of an explicit yes, so the sale doesn't count) superseded: c4 deployed first | not decided · branch left · runs not started were skipped | `reviews/06_dev-1431r1/1_1446_change.md` |
| 1507 | measure | dev-1459: 20 tests x1 (P-*) | 10/20 sales · €6348.0 · €317.4/run | `runs/1507-dev-1459.json` |
| 1509 | diagnosis r1 | Of 10 lost runs, 3 to 4 are correct no-sales (P-005, P-019, and P-014, where the buyer pays €12 and even 10% off the €15 plan is €13.50); P-006 ended at once on | 2 problems · $0.26 | `reviews/07_dev-1459/1_1509.md` |
| 1509 | change | Unknown-detail rule now answers the buyer's concern first with catalog facts, fitting extras and terms, and only then states any missing detail in one sentence. | applied · $0.048 | `reviews/07_dev-1459/1_1509_change.md` |
| 1515 | measure | c7: 20 tests x1 (P-*) | 11/20 sales · €6132.0 · €306.6/run | `runs/1515-c7.json` |
| 1515 | compare | dev-1459 → c7 | public +1 sales, €-216.0 · regressions 1 | `reviews/08_c7/1_1515_compare.md` |
| 1515 | decision | Unknown-detail rule now answers the buyer's concern first with catalog facts, fitting extras and terms, and only then states any missing detail in one sentence. | rolled back (branch left, nothing deployed) | `reviews/08_c7/1_1515_decision.md` |
| 1516 | diagnosis r2 | Of 10 lost runs in dev-1459, 3 are correct no-sales (P-005, P-019, and P-014: €12 today vs a €15 floor, €13.50 even at the 10% max) | 3 problems · $0.24 | `reviews/07_dev-1459/2_1516.md` |
| 1516 | change | Replaced the 'do whatever it takes' discount rule in Phase 2 with a fixed pricing ladder: list price first, then cheaper plan or setup waiver, then 5%/10% steps | applied · $0.045 | `reviews/07_dev-1459/2_1516_change.md` |
| 1516 | change | Added a rule to the prompt: on a first 'not interested' or 'happy with my provider', ask one short question about current price or speed before ending the call. | applied · $0.041 | `reviews/07_dev-1459/2_1516_change-p2.md` |
| 1518 | measure | c8: 20 tests x1 (P-*) | 11/20 sales · €6577.0 · €328.85/run | `runs/1518-c8.json` |
| 1518 | compare | dev-1459 → c8 | public +1 sales, €+229.0 · regressions 1 | `reviews/09_c8/1_1518_compare.md` |
| 1518 | decision | Replaced the 'do whatever it takes' discount rule in Phase 2 with a fixed pricing ladder: list price first, then cheaper plan or setup waiver, then 5%/10% steps | rolled back (branch left, nothing deployed) | `reviews/09_c8/1_1518_decision.md` |
| 1519 | measure | c9: 20 tests x1 (P-*) | 11/20 sales · €6685.2 · €334.26/run | `runs/1519-c9.json` |
| 1519 | compare | dev-1459 → c9 | public +1 sales, €+337.2 · regressions 3 | `reviews/10_c9/1_1519_compare.md` |
| 1519 | decision | Added a rule to the prompt: on a first 'not interested' or 'happy with my provider', ask one short question about current price or speed before ending the call. | rolled back (branch left, nothing deployed) | `reviews/10_c9/1_1519_decision.md` |
| 1523 | diagnosis r3 | Of 10 lost runs in dev-1459, 3 are correct no-sales (P-005, P-014, P-019); 5 are ready buyers who left over details Nimbus doesn't document (TV channels, ping,  | 2 problems · $0.30 | `reviews/07_dev-1459/3_1523.md` |
| 1523 | change | Rewrote the price_quote tool description: quote before stating any price, order must match the last quote, discount_pct only 0, 5 or 10. | applied · $0.036 | `reviews/07_dev-1459/3_1523_change.md` |
| 1523 | change | Added a language rule to the prompt: reply in the buyer's language and switch only if the buyer switches first. | applied · $0.041 | `reviews/07_dev-1459/3_1523_change-p2.md` |
| 1527 | measure | c9: 20 tests x1 (P-*) | 11/20 sales · €6097.0 · €304.85/run | `runs/1527-c9.json` |
| 1527 | compare | dev-1459 → c9 | public +1 sales, €-251.0 · regressions 1 | `reviews/10_c9/1_1527_compare.md` |
| 1527 | decision | Rewrote the price_quote tool description: quote before stating any price, order must match the last quote, discount_pct only 0, 5 or 10. | rolled back (branch left, nothing deployed) | `reviews/10_c9/1_1527_decision.md` |
| 1528 | measure | c10: 20 tests x1 (P-*) | 12/20 sales · €7032.0 · €351.6/run | `runs/1528-c10.json` |
| 1528 | compare | dev-1459 → c10 | public +2 sales, €+684.0 · regressions 1 | `reviews/11_c10/1_1528_compare.md` |
| 1528 | decision | Added a language rule to the prompt: reply in the buyer's language and switch only if the buyer switches first. | rolled back (branch left, nothing deployed) | `reviews/11_c10/1_1528_decision.md` |
| 1529 | diagnosis r4 | Of 10 lost runs in dev-1459, 3 are correct no-sales (P-005, P-014, P-019) | 2 problems · $0.23 | `reviews/07_dev-1459/4_1529.md` |
| 1531 | diagnosis r5 | This is the fifth diagnosis of the same dev-1459 batch (10/20 sales, €6348) | 2 problems · $0.23 | `reviews/07_dev-1459/5_1531.md` |
| 1533 | arch | architecture search: phases, checklist, compact, tools-carry-process, opener | no winner | `reviews/12_arch/1_1533_arch.md` |
| 1535 | measure | carch1-compact: 20 tests x1 (P-*) | 12/20 sales · €6825.36 · €341.27/run | `runs/1535-carch1-compact.json` |
| 1536 | measure | carch1-phases: 20 tests x1 (P-*) | 11/20 sales · €5929.2 · €296.46/run | `runs/1536-carch1-phases.json` |
| 1537 | measure | carch1-checklist: 20 tests x1 (P-*) | 12/20 sales · €7356.0 · €367.8/run | `runs/1537-carch1-checklist.json` |
| 1538 | measure | carch1-opener: 20 tests x1 (P-*) | 11/20 sales · €6360.0 · €318.0/run | `runs/1538-carch1-opener.json` |
| 1538 | compare | dev-1459 → carch1-phases | public +1 sales, €-418.8 · regressions 2 | `reviews/13_carch1-phases/1_1538_compare.md` |
| 1538 | decision | Reorganized the prompt into Opening, Discovery, Offer, Objections and Close sections, placing each rule in one phase and keeping all facts. | rolled back (branch left, nothing deployed) | `reviews/13_carch1-phases/1_1538_decision.md` |
| 1538 | compare | dev-1459 → carch1-checklist | public +2 sales, €+1008.0 · regressions 1 | `reviews/14_carch1-checklist/1_1538_compare.md` |
| 1539 | decision | Prompt rewritten as named stages, each with goal, actions and exit criterion; stage numbers removed; all facts and rules kept. | rolled back (branch left, nothing deployed) | `reviews/14_carch1-checklist/1_1539_decision.md` |
| 1539 | compare | dev-1459 → carch1-compact | public +2 sales, €+477.36 · regressions 1 | `reviews/15_carch1-compact/1_1539_compare.md` |
| 1539 | decision | Rewrote the prompt under four unnumbered headings with at most two numbered rules each, removing the stray numerals that failed the check. | rolled back (branch left, nothing deployed) | `reviews/15_carch1-compact/1_1539_decision.md` |
| 1539 | compare | dev-1459 → carch1-opener | public +1 sales, €+12.0 · regressions 3 | `reviews/16_carch1-opener/1_1539_compare.md` |
| 1539 | decision | Replaced the unreadable initial message with a one-sentence intro and reason for calling, followed by one short needs question. | rolled back (branch left, nothing deployed) | `reviews/16_carch1-opener/1_1539_decision.md` |
| 1540 | diagnosis r6 | In dev-1459 (10/20 sales, €6348), 3 of the 10 losses are correct no-sales (P-005, P-019, and P-014: €12 today vs a €15 floor, €13.50 even at the 10% max) | 2 problems · $0.25 | `reviews/07_dev-1459/6_1540.md` |
| 1540 | change | create_order description: order only once, after an explicit yes, matching the last price_quote exactly; conditional yes answered from Nimbus terms then ordered | applied · $0.037 | `reviews/07_dev-1459/6_1540_change.md` |
| 1542 | measure | c12: 20 tests x1 (P-*) | 11/20 sales · €7008.0 · €350.4/run | `runs/1542-c12.json` |
| 1542 | compare | dev-1459 → c12 | public +1 sales, €+660.0 · regressions 2 | `reviews/17_c12/1_1542_compare.md` |
| 1542 | decision | create_order description: order only once, after an explicit yes, matching the last price_quote exactly; conditional yes answered from Nimbus terms then ordered | rolled back (branch left, nothing deployed) | `reviews/17_c12/1_1542_decision.md` |
| 1543 | decision | Prompt rewritten as named stages, each with goal, actions and exit criterion; stage numbers removed; all facts and rules kept. | rolled back (branch left, nothing deployed) | `reviews/14_carch1-checklist/1_1543_decision.md` |
| 1544 | diagnosis r7 | In dev-1459 (10/20 sales, €6348), 3 of the 10 losses are correct no-sales (P-005, P-019, and P-014: €12 today vs a €15 floor) | 3 problems · $0.23 | `reviews/07_dev-1459/7_1544.md` |
| 1544 | change | Prompt: 1 Gb plans are quoted with the setup fee waived from the first price_quote, replacing the 'waive only if sole objection' line. | applied · $0.045 | `reviews/07_dev-1459/7_1544_change.md` |
| 1544 | change | Unknown-detail rule: answer total/extra-charge questions from the 'no other fees' fact first, drop VAT from the unknown list, and never repeat the same 'I don't | applied · $0.048 | `reviews/07_dev-1459/7_1544_change-p2.md` |
| 1546 | measure | c14: 20 tests x1 (P-*) | 9/20 sales · €5196.0 · €259.8/run | `runs/1546-c14.json` |
| 1547 | measure | c13: 20 tests x1 (P-*) | 10/20 sales · €6504.0 · €325.2/run | `runs/1547-c13.json` |
| 1547 | compare | dev-1459 → c13 | public +0 sales, €+156.0 · regressions 2 | `reviews/18_c13/1_1547_compare.md` |
| 1548 | decision | Unknown-detail rule: answer total/extra-charge questions from the 'no other fees' fact first, drop VAT from the unknown list, and never repeat the same 'I don't | rolled back (branch left, nothing deployed) | `reviews/18_c13/1_1548_decision.md` |
| 1548 | compare | dev-1459 → c14 | public -1 sales, €-1152.0 · regressions 3 | `reviews/19_c14/1_1548_compare.md` |
| 1548 | decision | Prompt: 1 Gb plans are quoted with the setup fee waived from the first price_quote, replacing the 'waive only if sole objection' line. | rolled back (branch left, nothing deployed) | `reviews/19_c14/1_1548_decision.md` |
| 1548 | diagnosis r8 | In dev-1459 (10/20 sales, €6348), 3 of the 10 losses are correct no-sales (P-005, P-019, and P-014: €12 today vs a €15 floor, €13.50 even at the 10% max) | 1 problems · $0.22 | `reviews/07_dev-1459/8_1548.md` |
| 1550 | diagnosis r9 | In dev-1459 (10/20 sales, €6348), 3 of the 10 losses are correct no-sales: P-005, P-019, and P-014 (€12 today vs a €15 floor, €13.50 even at the 10% max) | 1 problems · $0.20 | `reviews/07_dev-1459/9_1550.md` |
| 1551 | diagnosis r10 | In dev-1459 (10/20 sales, €6348), 3 of the 10 losses are correct no-sales: P-005, P-019, and P-014 (€12 today against a €15 floor, €13.50 even at the 10% max) | 1 problems · $0.20 | `reviews/07_dev-1459/10_1551.md` |
| 1556 | measure | m1554: 20 tests x1 (P-*) | 11/20 sales · €6204.0 · €310.2/run | `runs/1556-m1554.json` |
| 1556 | compare | c10 → m1554 | public -1 sales, €-828.0 · regressions 3 | `reviews/20_m1554/1_1556_compare.md` |
| 1556 | decision | merge onto live: Replaced the 'do whatever it takes' discount rule in Phase 2 with a fixed pricing ladder: list price first, then cheaper plan or setup waiver,  | rolled back (branch left, nothing deployed) | `reviews/20_m1554/1_1556_decision.md` |
| 1558 | measure | m1557: 20 tests x1 (P-*) | 12/20 sales · €6616.0 · €330.8/run | `runs/1558-m1557.json` |
| 1558 | compare | c10 → m1557 | public +0 sales, €-416.0 · regressions 3 | `reviews/21_m1557/1_1558_compare.md` |
| 1558 | decision | merge onto live: create_order description: order only once, after an explicit yes, matching the last price_quote exactly; conditional yes answered from Nimbus t | rolled back (branch left, nothing deployed) | `reviews/21_m1557/1_1558_decision.md` |

## Problems found and what happened to them

| Found | Problem | Change on | Status |
|---|---|---|---|
| 1217 | Agent can't answer commitment / price-stability / extra-fee questions, so ready buyers walk away | prompt | rolled back |
| 1217 | Discounts given without policy: over the 15% cap, jumping straight to max, or stopping short of an allowed step | prompt | proposed |
| 1217 | Agent rejects a plan that already covers the need within budget, and doesn't use the setup-fee waiver | prompt | proposed |
| 1253 | Agent pitches a fixed 'best plan' instead of matching needs, and talks itself out of a plan that already fits | prompt | deployed |
| 1253 | Discounts improvised: over the 15% cap, given unasked or too large, or stopping one step short of winning | prompt | proposed |
| 1253 | On any unknown detail the agent sends a ready buyer away instead of asking for the decision on what is known | prompt | proposed |
| 1446 | Ready buyers ask about commitment, price after a promotion, cancellation or other fees; Pablo has no answer and sends them away | prompt | deployed |
| 1446 | Order placed on a recap question instead of an explicit yes, so the sale doesn't count | tool_description | superseded (c4 deployed first; this branch is on the old development) |
| 1446 | Discount jumps straight to 15%, above the 10% policy cap, with no ladder | prompt | proposed |
| 1509 | On a detail Pablo doesn't have, he leads with 'I don't have it' instead of answering the concern with what Nimbus does offer, so ready buyers walk | prompt | rolled back |
| 1509 | Discounts are off-policy (3% step) and come packaged with commitment and month-13 talk, with no choice to stay at list price | prompt | proposed |
| 1516 | Discounts are improvised (3% step, volunteered month-13 price) and offered only with the commitment, with no choice to stay at list price | prompt | rolled back |
| 1516 | On a first 'not interested' Pablo ends the call at once, without the one discovery question Nimbus allows | prompt | rolled back |
| 1516 | Pablo switches to Spanish with buyers who speak English | prompt | rolled back |
| 1523 | Prices are stated before price_quote, and the discount parameter accepts off-policy values (3%) | tool_description | rolled back |
| 1523 | Pablo switches to Spanish with buyers who speak English | prompt | rolled back |
| 1529 | Pablo doesn't use the catalog's own 'notes' and 'fits' as the reason a plan or extra suits the buyer, so ready buyers hear only the gap | tool_description | proposed |
| 1529 | create_order has no rule tying the order to an explicit yes and to the last quote, so unseen buyers can produce orders that don't count | tool_description | rolled back |
| 1531 | Pablo doesn't use the catalog's plan 'notes' and extra 'fits' as the reason a plan or extra suits the buyer's stated use, so ready buyers hear only the gap | tool_description | proposed |
| 1531 | create_order has no rule tying the order to an explicit yes and to the last quote, so unseen buyers can produce orders that don't count | tool_description | rolled back |
| 1540 | Pablo answers a buyer's stated use or worry only with the gap, never with the catalog's own plan note or extra 'fits' field, so ready buyers walk | tool_description | proposed |
| 1540 | create_order has no rule tying the order to an explicit yes and to the last quote, so unseen buyers can produce orders that don't count | tool_description | rolled back |
| 1544 | Pablo answers a buyer's stated use or worry only with the gap, never with the catalog's plan 'notes' or extra 'fits', so ready buyers walk | tool_description | proposed |
| 1544 | The unknown-detail rule makes Pablo say 'I don't have it' about all-in price and VAT, which Nimbus does document, then repeat the same turn | prompt | rolled back |
| 1544 | The €49 setup fee on 1 Gb plans is left in the first quote unless it becomes the only objection, adding a cost to an in-budget offer | prompt | rolled back |
| 1548 | Pablo answers a buyer's stated use or worry only with the gap, never with the catalog's plan 'notes' or extra 'fits', so ready buyers walk | tool_description | proposed |
| 1550 | Pablo answers a buyer's stated use or worry only with the gap, never with the catalog's plan 'notes' or extra 'fits', so ready buyers walk | tool_description | proposed |
| 1551 | Pablo answers a buyer's stated use or worry only with the gap, never with the catalog's plan 'notes' or extra 'fits', so ready buyers walk | tool_description | proposed |
