# Decision · 1519 · rolled back (branch left, nothing deployed)

```
## v9 · 15:19 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: On a first 'not interested' Pablo ends the call at once, without the one discovery question Nimbus allows — runs d953275b · `reviews/07_dev-1459/2_1516.json`
change:   Added a rule to the prompt: on a first 'not interested' or 'happy with my provider', ask one short question about current price or speed before ending the call. · branch `coach-151623-on-a-first-not-interested-pabl` · diff in `reviews/07_dev-1459/2_1516_change-p2.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6685.2 · holdout not measured · regressions: P-015, P-016, P-020
gate:     FAIL public sales +1 (need ≥ +2) · PASS public revenue €+337.2 (need ≥ €+0.0) · FAIL regressions ['P-015', 'P-016', 'P-020'] (max 1) · FAIL new discount penalties ['P-011'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
```
