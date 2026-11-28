# Decision · 1548 · rolled back (branch left, nothing deployed)

```
## v19 · 15:48 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: The €49 setup fee on 1 Gb plans is left in the first quote unless it becomes the only objection, adding a cost to an in-budget offer — runs 7af4ca50, f736a360, f121386b, 4eeefc40 · `reviews/07_dev-1459/7_1544.json`
change:   Prompt: 1 Gb plans are quoted with the setup fee waived from the first price_quote, replacing the 'waive only if sole objection' line. · branch `coach-154450-the-49-setup-fee-on-1-gb-plans` · diff in `reviews/07_dev-1459/7_1544_change.md`
result:   public 10/20 → 9/20 sales, €6348.0 → €5196.0 · holdout not measured · regressions: P-001, P-012, P-015
gate:     FAIL public sales -1 (need ≥ +2) · FAIL public revenue €-1152.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-012', 'P-015'] (max 1) · FAIL new discount penalties ['P-014'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
```
