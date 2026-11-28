# Decision · 1558 · rolled back (branch left, nothing deployed)

```
## v22 · 15:58 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: create_order has no rule tying the order to an explicit yes and to the last quote, so unseen buyers can produce orders that don't count — runs 54527ce9, 4eeefc40 · `reviews/07_dev-1459/6_1540.json`
change:   merge onto live: create_order description: order only once, after an explicit yes, matching the last price_quote exactly; conditional yes answered from Nimbus terms then ordered in the same turn. · branch `merge-155658-154035-create-order-has-` · diff in `reviews/21_m1557/1558_merge_change.md`
result:   public 12/20 → 12/20 sales, €7032.0 → €6616.0 · holdout not measured · regressions: P-009, P-012, P-014
gate:     FAIL public sales +0 (need ≥ +2) · FAIL public revenue €-416.0 (need ≥ €+0.0) · FAIL regressions ['P-009', 'P-012', 'P-014'] (max 1) · FAIL new discount penalties ['P-014'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
```
