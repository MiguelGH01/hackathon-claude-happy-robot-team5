# Decision · 1243 · rolled back (branch left, nothing deployed)

```
## v2 · 12:43 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Agent can't answer commitment / price-stability / extra-fee questions, so ready buyers walk away — runs c7213d17, 9622a637, 4081283c, d035b7da, 81d5cd6f, 5b2e56ed (+4 more) · `reviews/01_baseline/1_1217.json`
change:   Added a Nimbus facts section to the prompt so the agent answers commitment, price-stability and fee questions from documented terms, keeping the get_catalog line. · branch `coach-1222-agent-can-t-answer-commitment` · diff in `reviews/01_baseline/1_1222_change.md`
result:   public 18/40 → 18/40 sales, €10591.6 → €8749.2 · holdout not measured · regressions: P-003, P-012
gate:     FAIL public sales +0 (need ≥ +2) · FAIL public revenue €-1842.4 (need ≥ €+0.0) · FAIL regressions ['P-003', 'P-012'] (max 1) · PASS new discount penalties none · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    no veto
```
