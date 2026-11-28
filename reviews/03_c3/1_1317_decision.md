# Decision · 1317 · deployed

```
## v4 · 13:17 · deployed
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Agent pitches a fixed 'best plan' instead of matching needs, and talks itself out of a plan that already fits — runs b447c241, 8df997b1, 799807cf, c7213d17, 75b2764b, 4081283c · `reviews/01_baseline/2_1253.json`
change:   Phase 1: ask for needs if unknown, recommend the cheapest single plan covering them, treat included extras as a fit, waive the setup fee when it is the only objection; removed the fixed best-plan pitch and the 50 euro anchor. · branch `coach-1253-agent-pitches-a-fixed-best-pla` · diff in `reviews/01_baseline/2_1253_change.md`
result:   public 18/40 → 20/40 sales, €10591.6 → €13534.4 · holdout not measured · regressions: P-006 (suspected P-006; on re-run none sold → confirmed)
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+2942.8 (need ≥ €+0.0) · PASS regressions ['P-006'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py without --holdout): public tests only
judge:    no veto
shipped:  PR 01a22216 merged into development-branch · live as Deployment f5290fc
```
