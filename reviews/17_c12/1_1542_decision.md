# Decision · 1542 · rolled back (branch left, nothing deployed)

```
## v16 · 15:42 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: create_order has no rule tying the order to an explicit yes and to the last quote, so unseen buyers can produce orders that don't count — runs 54527ce9, 4eeefc40 · `reviews/07_dev-1459/6_1540.json`
change:   create_order description: order only once, after an explicit yes, matching the last price_quote exactly; conditional yes answered from Nimbus terms then ordered in the same turn. · branch `coach-154035-create-order-has-no-rule-tying` · diff in `reviews/07_dev-1459/6_1540_change.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €7008.0 · holdout not measured · regressions: P-001, P-016
gate:     FAIL public sales +1 (need ≥ +2) · PASS public revenue €+660.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-016'] (max 1) · FAIL new discount penalties ['P-011'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
```
