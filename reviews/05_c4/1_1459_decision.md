# Decision · 1459 · deployed

```
## v6 · 14:59 · deployed
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Ready buyers ask about commitment, price after a promotion, cancellation or other fees; Pablo has no answer and sends them away — runs fdc2cb1f, b57a7887, 578b9c5c, d0a4b8dd, b3522de3, d377b188 (+3 more) · `reviews/06_dev-1431r1/1_1446.json`
change:   Added a Nimbus terms section (commitment, fees, month-13 price, portability) answered only when asked, plus a rule for unknown details; removed 'let them decide in their own time'. · branch `coach-144648-ready-buyers-ask-about-commitm` · diff in `reviews/06_dev-1431r1/1_1446_change-p1.md`
result:   public 8/20 → 10/20 sales, €4573.0 → €5905.0 · holdout not measured · regressions: P-001 (suspected P-001; on re-run none sold → confirmed)
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+1332.0 (need ≥ €+0.0) · PASS regressions ['P-001'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
shipped:  PR 01a22274 merged into development-branch · live as Deployment 2fc98ed
```
