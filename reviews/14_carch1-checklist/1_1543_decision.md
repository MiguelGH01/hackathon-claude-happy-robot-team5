# Decision · 1543 · rolled back (branch left, nothing deployed)

```
## v17 · 15:43 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: checklist — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Prompt rewritten as named stages, each with goal, actions and exit criterion; stage numbers removed; all facts and rules kept. · branch `arch-153405-checklist` · diff in `reviews/12_arch/1_1533_arch-checklist.md`
result:   public 10/20 → 12/20 sales, €6348.0 → €7356.0 · holdout not measured · regressions: P-016
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+1008.0 (need ≥ €+0.0) · PASS regressions ['P-016'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    VETO: The 'Questions and objections' exit allows 'or has declined clearly', but the next stage, 'Recap and order', still says 'Ask if they want to go ahead'. A buyer who has just declined gets asked again.; 'Recap and order' can only be exited with 'an explicit yes', and the prompt says 'Do not move to the next stage until the exit criterion of the current stage is true'. A declining buyer can never reach 'Stage: End', so the agent keeps asking for the sale.; That loop conflicts with the rule kept in the prompt: 'Be respectful of the customer's decision and do not pressure for a yes.' The decline path needs to go straight to End.
```
