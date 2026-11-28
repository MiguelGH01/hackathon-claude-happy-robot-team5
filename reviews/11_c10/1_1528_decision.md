# Decision · 1528 · rolled back (branch left, nothing deployed)

```
## v11 · 15:28 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Pablo switches to Spanish with buyers who speak English — runs d953275b, 3b9fa2da, f121386b, 928a715e · `reviews/07_dev-1459/3_1523.json`
change:   Added a language rule to the prompt: reply in the buyer's language and switch only if the buyer switches first. · branch `coach-152347-pablo-switches-to-spanish-with` · diff in `reviews/07_dev-1459/3_1523_change-p2.md`
result:   public 10/20 → 12/20 sales, €6348.0 → €7032.0 · holdout not measured · regressions: P-020
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+684.0 (need ≥ €+0.0) · PASS regressions ['P-020'] (max 1) · FAIL new discount penalties ['P-011'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
```
