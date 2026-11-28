# Decision · 1538 · rolled back (branch left, nothing deployed)

```
## v12 · 15:38 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: phases — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Reorganized the prompt into Opening, Discovery, Offer, Objections and Close sections, placing each rule in one phase and keeping all facts. · branch `arch-153403-phases` · diff in `reviews/12_arch/1_1533_arch-phases.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €5929.2 · holdout not measured · regressions: P-003, P-016
gate:     FAIL public sales +1 (need ≥ +2) · FAIL public revenue €-418.8 (need ≥ €+0.0) · FAIL regressions ['P-003', 'P-016'] (max 1) · PASS new discount penalties none · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    no veto
```
