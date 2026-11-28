# Decision · 1518 · rolled back (branch left, nothing deployed)

```
## v8 · 15:18 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Discounts are improvised (3% step, volunteered month-13 price) and offered only with the commitment, with no choice to stay at list price — runs 052f1ac1 · `reviews/07_dev-1459/2_1516.json`
change:   Replaced the 'do whatever it takes' discount rule in Phase 2 with a fixed pricing ladder: list price first, then cheaper plan or setup waiver, then 5%/10% steps only, offered as a choice with the no-commitment list price. · branch `coach-151623-discounts-are-improvised-3-ste` · diff in `reviews/07_dev-1459/2_1516_change.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6577.0 · holdout not measured · regressions: P-001
gate:     FAIL public sales +1 (need ≥ +2) · PASS public revenue €+229.0 (need ≥ €+0.0) · PASS regressions ['P-001'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
```
