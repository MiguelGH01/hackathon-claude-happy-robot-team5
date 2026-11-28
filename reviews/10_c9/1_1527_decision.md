# Decision · 1527 · rolled back (branch left, nothing deployed)

```
## v10 · 15:27 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Prices are stated before price_quote, and the discount parameter accepts off-policy values (3%) — runs 54527ce9, 588bb297, 052f1ac1 · `reviews/07_dev-1459/3_1523.json`
change:   Rewrote the price_quote tool description: quote before stating any price, order must match the last quote, discount_pct only 0, 5 or 10. · branch `coach-152347-prices-are-stated-before-price` · diff in `reviews/07_dev-1459/3_1523_change.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6097.0 · holdout not measured · regressions: P-003
gate:     FAIL public sales +1 (need ≥ +2) · FAIL public revenue €-251.0 (need ≥ €+0.0) · PASS regressions ['P-003'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
```
