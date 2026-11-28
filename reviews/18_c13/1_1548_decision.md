# Decision · 1548 · rolled back (branch left, nothing deployed)

```
## v18 · 15:48 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: The unknown-detail rule makes Pablo say 'I don't have it' about all-in price and VAT, which Nimbus does document, then repeat the same turn — runs 5aa473c9, b249cb49, 55194688 · `reviews/07_dev-1459/7_1544.json`
change:   Unknown-detail rule: answer total/extra-charge questions from the 'no other fees' fact first, drop VAT from the unknown list, and never repeat the same 'I don't have that' sentence. · branch `coach-154450-the-unknown-detail-rule-makes` · diff in `reviews/07_dev-1459/7_1544_change-p2.md`
result:   public 10/20 → 10/20 sales, €6348.0 → €6504.0 · holdout not measured · regressions: P-001, P-016
gate:     FAIL public sales +0 (need ≥ +2) · PASS public revenue €+156.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-016'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    VETO: The new rule tells Pablo to answer any extra-charge question first with 'everything they pay each month, with no other fees.' Nimbus data lists a 49 EUR setup fee on the 1G plans (FIB_1G_2, FIB_1G_4). Leading with 'no other fees' can hide that charge from the buyer.; The rule also states that the price_quote monthly price is everything the buyer pays. When a discount is applied, Nimbus facts say that from month 13 the plan returns to list price, so this claim is wrong for discounted deals.; The diff drops VAT from the unknown list, so VAT questions now get the 'no other fees' answer. That implies VAT is included, but Nimbus data never mentions VAT, contrary to the problem statement's claim that it is documented.; The numbers look like noise: sales are unchanged at 10/20, there are 2 regressions (P-001, P-016) against 2 gains, and revenue moved by only +156.
```
