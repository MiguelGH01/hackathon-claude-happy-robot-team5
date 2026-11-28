# Decision · 1539 · rolled back (branch left, nothing deployed)

```
## v14 · 15:39 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: compact — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Rewrote the prompt under four unnumbered headings with at most two numbered rules each, removing the stray numerals that failed the check. · branch `arch-153359-compact` · diff in `reviews/12_arch/1_1533_arch-compact.md`
result:   public 10/20 → 12/20 sales, €6348.0 → €6825.36 · holdout not measured · regressions: P-016
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+477.36 (need ≥ €+0.0) · PASS regressions ['P-016'] (max 1) · FAIL new discount penalties ['P-011'] · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    VETO: Contradiction kept, now in the same section: 'If the customer hesitates, do whatever it takes so the customer doesn't leave' (Objections rule 1) directly conflicts with 'Respect the customer's decision. Don't pressure them for a yes.' (Objections rule 2).; Pressure language kept: 'do whatever it takes so the customer doesn't leave' and 'Always try to leave the call with a sale' push for a yes, against company_docs objections ('do not push', 'Call me later: offer to call back, do not insist').; 'Use price_quote to give them the best possible price' on any hesitation conflicts with company_docs 'A discount is the last step, not the first.'; The +2 sales over 20 runs, with a regression on P-016, is small enough to be noise for a change billed as a restructure that keeps every rule.
```
