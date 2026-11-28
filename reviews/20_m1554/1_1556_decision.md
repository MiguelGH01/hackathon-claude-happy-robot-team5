# Decision · 1556 · rolled back (branch left, nothing deployed)

```
## v21 · 15:56 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Discounts are improvised (3% step, volunteered month-13 price) and offered only with the commitment, with no choice to stay at list price — runs 052f1ac1 · `reviews/07_dev-1459/2_1516.json`
change:   merge onto live: Replaced the 'do whatever it takes' discount rule in Phase 2 with a fixed pricing ladder: list price first, then cheaper plan or setup waiver, then 5%/10% steps only, offered as a choice with the no-commitment list price. · branch `merge-155439-151623-discounts-are-imp` · diff in `reviews/20_m1554/1556_merge_change.md`
result:   public 12/20 → 11/20 sales, €7032.0 → €6204.0 · holdout not measured · regressions: P-001, P-003, P-017
gate:     FAIL public sales -1 (need ≥ +2) · FAIL public revenue €-828.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-003', 'P-017'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
```
