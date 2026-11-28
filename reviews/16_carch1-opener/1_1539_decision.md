# Decision · 1539 · rolled back (branch left, nothing deployed)

```
## v15 · 15:39 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: opener — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Replaced the unreadable initial message with a one-sentence intro and reason for calling, followed by one short needs question. · branch `arch-153342-opener` · diff in `reviews/12_arch/1_1533_arch-opener.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6360.0 · holdout not measured · regressions: P-001, P-003, P-016
gate:     FAIL public sales +1 (need ≥ +2) · PASS public revenue €+12.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-003', 'P-016'] (max 1) · FAIL new discount penalties ['P-011'] · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    VETO: The opener says 'You left your number on our website to hear about our fiber and mobile offers.' Nimbus's data does not say buyers come from website sign-ups. If a buyer did not request contact, this is a false claim made to the buyer.; The numbers look like noise. The change gained 1 sale over 20 runs (+12 EUR revenue, +0.6 revenue/run), with 3 regressions (P-001, P-003, P-016) against 4 gains, so the result is not a reliable improvement.
```
