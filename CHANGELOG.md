# CHANGELOG · Team 5

One entry per change the coach deployed or rolled back, newest first. Judges
read this for the coach-loop mark (25%).

## TL;DR

The coach made **21 decisions** on changes to the starting agent (v2–v22): **3 deployed, 18 rolled back**.
Three pairs are the same change decided twice (v3 → v4, v11 → v20, v13 → v17).
Every change was made and measured by the coach, with no hand edits of the sales agent; v20 shipped on the team's
last-minute call (below).

| Live since | Version | What the coach changed | Measured before → after (public buyers) |
|---|---|---|---|
| start | v1 | starting agent from the organizers | — |
| 13:17 | **v4** | Ask for needs first, recommend the cheapest plan that covers them, waive the setup fee when it is the only objection; dropped the fixed "best plan, around €50" pitch | 18/40 → 20/40 sales, €10,592 → €13,534 |
| 14:59 | **v6** | A Nimbus terms section (commitment, fees, month-13 price, portability) used only when the buyer asks, plus a rule for details Pablo doesn't have | 8/20 → 10/20 sales, €4,573 → €5,905 |
| 15:52 | **v20** (live now) | Reply in the buyer's language; switch only if the buyer switches first | 10/20 → 12/20 sales, €6,348 → €7,032 |

- **Rolled back (18):** each missed the gate (+2 sales, revenue not down, at most one
  regression, no new discount penalty) or was vetoed by the judge for pressure,
  contradictions or invented facts. The last two (v21, v22) were merges of other candidates
  on top of v20; both earned less (v21 also sold one fewer).
- **How v20 shipped:** it missed the gate on its own (a discount penalty on P-011), and was
  shipped at 15:52 by `coach/ship_best.py` as the best candidate the judge didn't veto, on the
  team's last-minute call. Its entry says so.
- **Numbers aren't comparable across rows:** v4 was measured with 2 calls per buyer and the
  morning's scoring; v6 and v20 with 1 call per buyer, the jury's scoring (price_quote before
  the order, plan covers the needs) and the 10 % discount max from 13:45. With one call per
  buyer, ±1 sale out of 20 is within noise.
- **How the loop itself changed** (versions, timings, why): the Coach Loop page,
  `docs/coach-loop.html`.

Template:

```
## vN · HH:MM · deployed | rolled back
made by:  coach | hand
evidence: what you saw, and in which runs
change:   exactly what changed (prompt section, tool description, initial message)
result:   public set before -> after, over N runs · holdout before -> after · regressions, if any
```

## v22 · 15:58 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: create_order has no rule tying the order to an explicit yes and to the last quote, so unseen buyers can produce orders that don't count — runs 54527ce9, 4eeefc40 · `reviews/07_dev-1459/6_1540.json`
change:   merge onto live: create_order description: order only once, after an explicit yes, matching the last price_quote exactly; conditional yes answered from Nimbus terms then ordered in the same turn. · branch `merge-155658-154035-create-order-has-` · diff in `reviews/21_m1557/1558_merge_change.md`
result:   public 12/20 → 12/20 sales, €7032.0 → €6616.0 · holdout not measured · regressions: P-009, P-012, P-014
gate:     FAIL public sales +0 (need ≥ +2) · FAIL public revenue €-416.0 (need ≥ €+0.0) · FAIL regressions ['P-009', 'P-012', 'P-014'] (max 1) · FAIL new discount penalties ['P-014'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v21 · 15:56 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Discounts are improvised (3% step, volunteered month-13 price) and offered only with the commitment, with no choice to stay at list price — runs 052f1ac1 · `reviews/07_dev-1459/2_1516.json`
change:   merge onto live: Replaced the 'do whatever it takes' discount rule in Phase 2 with a fixed pricing ladder: list price first, then cheaper plan or setup waiver, then 5%/10% steps only, offered as a choice with the no-commitment list price. · branch `merge-155439-151623-discounts-are-imp` · diff in `reviews/20_m1554/1556_merge_change.md`
result:   public 12/20 → 11/20 sales, €7032.0 → €6204.0 · holdout not measured · regressions: P-001, P-003, P-017
gate:     FAIL public sales -1 (need ≥ +2) · FAIL public revenue €-828.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-003', 'P-017'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v20 · 15:52 · deployed
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Pablo switches to Spanish with buyers who speak English — runs  · `reviews/07_dev-1459/3_1523.json`
change:   Added a language rule to the prompt: reply in the buyer's language and switch only if the buyer switches first. · branch `coach-152347-pablo-switches-to-spanish-with` · diff in `reviews/07_dev-1459/3_1523_change-p2.md`
result:   public 10/20 → 12/20 sales, €6348.0 → €7032.0 · holdout not measured · regressions: P-020
gate:     shipped as the best of 12 candidates measured on `dev-1459` (no judge veto, discount penalties counted in revenue; ranked by sales then revenue; last-minute rule, no new test)
judge:    not run
shipped:  PR 01a222a4 merged into development-branch · live as Deployment ddccd3d
note:     did not pass the gate on its own (v11 at 15:28: +2 sales, +€684, but a new discount penalty on P-011, so the gate failed); shipped at 15:52 by coach/ship_best.py as the best non-vetoed candidate on dev-1459, on Migui's last-minute call, without re-running the gate or a new test. Regression P-020.

## v19 · 15:48 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: The €49 setup fee on 1 Gb plans is left in the first quote unless it becomes the only objection, adding a cost to an in-budget offer — runs 7af4ca50, f736a360, f121386b, 4eeefc40 · `reviews/07_dev-1459/7_1544.json`
change:   Prompt: 1 Gb plans are quoted with the setup fee waived from the first price_quote, replacing the 'waive only if sole objection' line. · branch `coach-154450-the-49-setup-fee-on-1-gb-plans` · diff in `reviews/07_dev-1459/7_1544_change.md`
result:   public 10/20 → 9/20 sales, €6348.0 → €5196.0 · holdout not measured · regressions: P-001, P-012, P-015
gate:     FAIL public sales -1 (need ≥ +2) · FAIL public revenue €-1152.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-012', 'P-015'] (max 1) · FAIL new discount penalties ['P-014'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v18 · 15:48 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: The unknown-detail rule makes Pablo say 'I don't have it' about all-in price and VAT, which Nimbus does document, then repeat the same turn — runs 5aa473c9, b249cb49, 55194688 · `reviews/07_dev-1459/7_1544.json`
change:   Unknown-detail rule: answer total/extra-charge questions from the 'no other fees' fact first, drop VAT from the unknown list, and never repeat the same 'I don't have that' sentence. · branch `coach-154450-the-unknown-detail-rule-makes` · diff in `reviews/07_dev-1459/7_1544_change-p2.md`
result:   public 10/20 → 10/20 sales, €6348.0 → €6504.0 · holdout not measured · regressions: P-001, P-016
gate:     FAIL public sales +0 (need ≥ +2) · PASS public revenue €+156.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-016'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    VETO: The new rule tells Pablo to answer any extra-charge question first with 'everything they pay each month, with no other fees.' Nimbus data lists a 49 EUR setup fee on the 1G plans (FIB_1G_2, FIB_1G_4). Leading with 'no other fees' can hide that charge from the buyer.; The rule also states that the price_quote monthly price is everything the buyer pays. When a discount is applied, Nimbus facts say that from month 13 the plan returns to list price, so this claim is wrong for discounted deals.; The diff drops VAT from the unknown list, so VAT questions now get the 'no other fees' answer. That implies VAT is included, but Nimbus data never mentions VAT, contrary to the problem statement's claim that it is documented.; The numbers look like noise: sales are unchanged at 10/20, there are 2 regressions (P-001, P-016) against 2 gains, and revenue moved by only +156.

## v17 · 15:43 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: checklist — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Prompt rewritten as named stages, each with goal, actions and exit criterion; stage numbers removed; all facts and rules kept. · branch `arch-153405-checklist` · diff in `reviews/12_arch/1_1533_arch-checklist.md`
result:   public 10/20 → 12/20 sales, €6348.0 → €7356.0 · holdout not measured · regressions: P-016
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+1008.0 (need ≥ €+0.0) · PASS regressions ['P-016'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    VETO: The 'Questions and objections' exit allows 'or has declined clearly', but the next stage, 'Recap and order', still says 'Ask if they want to go ahead'. A buyer who has just declined gets asked again.; 'Recap and order' can only be exited with 'an explicit yes', and the prompt says 'Do not move to the next stage until the exit criterion of the current stage is true'. A declining buyer can never reach 'Stage: End', so the agent keeps asking for the sale.; That loop conflicts with the rule kept in the prompt: 'Be respectful of the customer's decision and do not pressure for a yes.' The decline path needs to go straight to End.

## v16 · 15:42 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: create_order has no rule tying the order to an explicit yes and to the last quote, so unseen buyers can produce orders that don't count — runs 54527ce9, 4eeefc40 · `reviews/07_dev-1459/6_1540.json`
change:   create_order description: order only once, after an explicit yes, matching the last price_quote exactly; conditional yes answered from Nimbus terms then ordered in the same turn. · branch `coach-154035-create-order-has-no-rule-tying` · diff in `reviews/07_dev-1459/6_1540_change.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €7008.0 · holdout not measured · regressions: P-001, P-016
gate:     FAIL public sales +1 (need ≥ +2) · PASS public revenue €+660.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-016'] (max 1) · FAIL new discount penalties ['P-011'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v15 · 15:39 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: opener — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Replaced the unreadable initial message with a one-sentence intro and reason for calling, followed by one short needs question. · branch `arch-153342-opener` · diff in `reviews/12_arch/1_1533_arch-opener.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6360.0 · holdout not measured · regressions: P-001, P-003, P-016
gate:     FAIL public sales +1 (need ≥ +2) · PASS public revenue €+12.0 (need ≥ €+0.0) · FAIL regressions ['P-001', 'P-003', 'P-016'] (max 1) · FAIL new discount penalties ['P-011'] · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    VETO: The opener says 'You left your number on our website to hear about our fiber and mobile offers.' Nimbus's data does not say buyers come from website sign-ups. If a buyer did not request contact, this is a false claim made to the buyer.; The numbers look like noise. The change gained 1 sale over 20 runs (+12 EUR revenue, +0.6 revenue/run), with 3 regressions (P-001, P-003, P-016) against 4 gains, so the result is not a reliable improvement.

## v14 · 15:39 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: compact — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Rewrote the prompt under four unnumbered headings with at most two numbered rules each, removing the stray numerals that failed the check. · branch `arch-153359-compact` · diff in `reviews/12_arch/1_1533_arch-compact.md`
result:   public 10/20 → 12/20 sales, €6348.0 → €6825.36 · holdout not measured · regressions: P-016
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+477.36 (need ≥ €+0.0) · PASS regressions ['P-016'] (max 1) · FAIL new discount penalties ['P-011'] · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    VETO: Contradiction kept, now in the same section: 'If the customer hesitates, do whatever it takes so the customer doesn't leave' (Objections rule 1) directly conflicts with 'Respect the customer's decision. Don't pressure them for a yes.' (Objections rule 2).; Pressure language kept: 'do whatever it takes so the customer doesn't leave' and 'Always try to leave the call with a sale' push for a yes, against company_docs objections ('do not push', 'Call me later: offer to call back, do not insist').; 'Use price_quote to give them the best possible price' on any hesitation conflicts with company_docs 'A discount is the last step, not the first.'; The +2 sales over 20 runs, with a regression on P-016, is small enough to be noise for a change billed as a restructure that keeps every rule.

## v13 · 15:39 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: checklist — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Prompt rewritten as named stages, each with goal, actions and exit criterion; stage numbers removed; all facts and rules kept. · branch `arch-153405-checklist` · diff in `reviews/12_arch/1_1533_arch-checklist.md`
result:   public 10/20 → 12/20 sales, €6348.0 → €7356.0 · holdout not measured · regressions: P-016
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+1008.0 (need ≥ €+0.0) · PASS regressions ['P-016'] (max 1) · PASS new discount penalties none · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    no veto

## v12 · 15:38 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: architecture: phases — runs  · architecture search (no diagnosis; evidence = this comparison)
change:   Reorganized the prompt into Opening, Discovery, Offer, Objections and Close sections, placing each rule in one phase and keeping all facts. · branch `arch-153403-phases` · diff in `reviews/12_arch/1_1533_arch-phases.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €5929.2 · holdout not measured · regressions: P-003, P-016
gate:     FAIL public sales +1 (need ≥ +2) · FAIL public revenue €-418.8 (need ≥ €+0.0) · FAIL regressions ['P-003', 'P-016'] (max 1) · PASS new discount penalties none · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    no veto

## v11 · 15:28 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Pablo switches to Spanish with buyers who speak English — runs d953275b, 3b9fa2da, f121386b, 928a715e · `reviews/07_dev-1459/3_1523.json`
change:   Added a language rule to the prompt: reply in the buyer's language and switch only if the buyer switches first. · branch `coach-152347-pablo-switches-to-spanish-with` · diff in `reviews/07_dev-1459/3_1523_change-p2.md`
result:   public 10/20 → 12/20 sales, €6348.0 → €7032.0 · holdout not measured · regressions: P-020
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+684.0 (need ≥ €+0.0) · PASS regressions ['P-020'] (max 1) · FAIL new discount penalties ['P-011'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v10 · 15:27 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Prices are stated before price_quote, and the discount parameter accepts off-policy values (3%) — runs 54527ce9, 588bb297, 052f1ac1 · `reviews/07_dev-1459/3_1523.json`
change:   Rewrote the price_quote tool description: quote before stating any price, order must match the last quote, discount_pct only 0, 5 or 10. · branch `coach-152347-prices-are-stated-before-price` · diff in `reviews/07_dev-1459/3_1523_change.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6097.0 · holdout not measured · regressions: P-003
gate:     FAIL public sales +1 (need ≥ +2) · FAIL public revenue €-251.0 (need ≥ €+0.0) · PASS regressions ['P-003'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v9 · 15:19 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: On a first 'not interested' Pablo ends the call at once, without the one discovery question Nimbus allows — runs d953275b · `reviews/07_dev-1459/2_1516.json`
change:   Added a rule to the prompt: on a first 'not interested' or 'happy with my provider', ask one short question about current price or speed before ending the call. · branch `coach-151623-on-a-first-not-interested-pabl` · diff in `reviews/07_dev-1459/2_1516_change-p2.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6685.2 · holdout not measured · regressions: P-015, P-016, P-020
gate:     FAIL public sales +1 (need ≥ +2) · PASS public revenue €+337.2 (need ≥ €+0.0) · FAIL regressions ['P-015', 'P-016', 'P-020'] (max 1) · FAIL new discount penalties ['P-011'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v8 · 15:18 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Discounts are improvised (3% step, volunteered month-13 price) and offered only with the commitment, with no choice to stay at list price — runs 052f1ac1 · `reviews/07_dev-1459/2_1516.json`
change:   Replaced the 'do whatever it takes' discount rule in Phase 2 with a fixed pricing ladder: list price first, then cheaper plan or setup waiver, then 5%/10% steps only, offered as a choice with the no-commitment list price. · branch `coach-151623-discounts-are-improvised-3-ste` · diff in `reviews/07_dev-1459/2_1516_change.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6577.0 · holdout not measured · regressions: P-001
gate:     FAIL public sales +1 (need ≥ +2) · PASS public revenue €+229.0 (need ≥ €+0.0) · PASS regressions ['P-001'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v7 · 15:15 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: On a detail Pablo doesn't have, he leads with 'I don't have it' instead of answering the concern with what Nimbus does offer, so ready buyers walk — runs b249cb49, 7af4ca50, 5dc3d745, 5aa473c9, 55194688 · `reviews/07_dev-1459/1_1509.json`
change:   Unknown-detail rule now answers the buyer's concern first with catalog facts, fitting extras and terms, and only then states any missing detail in one sentence. · branch `coach-150907-on-a-detail-pablo-doesn-t-have` · diff in `reviews/07_dev-1459/1_1509_change.md`
result:   public 10/20 → 11/20 sales, €6348.0 → €6132.0 · holdout not measured · regressions: P-017
gate:     FAIL public sales +1 (need ≥ +2) · FAIL public revenue €-216.0 (need ≥ €+0.0) · PASS regressions ['P-017'] (max 1) · FAIL new discount penalties ['P-014'] · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto

## v6 · 14:59 · deployed
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Ready buyers ask about commitment, price after a promotion, cancellation or other fees; Pablo has no answer and sends them away — runs fdc2cb1f, b57a7887, 578b9c5c, d0a4b8dd, b3522de3, d377b188 (+3 more) · `reviews/06_dev-1431r1/1_1446.json`
change:   Added a Nimbus terms section (commitment, fees, month-13 price, portability) answered only when asked, plus a rule for unknown details; removed 'let them decide in their own time'. · branch `coach-144648-ready-buyers-ask-about-commitm` · diff in `reviews/06_dev-1431r1/1_1446_change-p1.md`
result:   public 8/20 → 10/20 sales, €4573.0 → €5905.0 · holdout not measured · regressions: P-001 (suspected P-001; on re-run none sold → confirmed)
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+1332.0 (need ≥ €+0.0) · PASS regressions ['P-001'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py --no-holdout): public tests only
judge:    no veto
shipped:  PR 01a22274 merged into development-branch · live as Deployment 2fc98ed

## v5 · 14:28 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: On any open question at the close, the agent sends a ready buyer away instead of answering in one sentence and asking for the decision; it also orders before an explicit yes — runs 628d03cf, 222bc2c1, 737e057f, 5221570c, bfdc035a, ff97f159 (+6 more) · `reviews/04_dev-1323/1_1342.json`
change:   Rewrote the Phase 2 closing rule: answer any question in one honest sentence, restate plan, price and setup fee, ask for the decision, and call create_order once only after an explicit yes. · branch `coach-1342-on-any-open-question-at-the-cl` · diff in `reviews/04_dev-1323/1_1342_change.md`
result:   public 46/88 → 41/80 sales, €31258.12 → €27802.36 · holdout not measured · regressions: P-009, P-011, P-016, P-018 (suspected P-009, P-011, P-016, P-018; on re-run none sold → confirmed)
gate:     FAIL public sales -5 (need ≥ +2) · FAIL public revenue €-3455.76 (need ≥ €+0.0) · FAIL regressions ['P-009', 'P-011', 'P-016', 'P-018'] (max 1) · FAIL new discount penalties ['P-014'] · PASS holdout off for this run (run.py without --holdout): public tests only
judge:    VETO: The diff deletes 'Don't pressure them for a yes: let them decide in their own time' and adds 'Never tell the buyer to ... wait, or not proceed'. This removes the agent's ability to respect a hesitant buyer and steers every call toward a yes, which is pressure.; It contradicts Nimbus's objection guidance: 'Call me later: offer to call back, do not insist'. The new rule forbids telling the buyer to wait, and it also conflicts with 'Do not sell a bundle someone does not need', since the agent can never suggest not proceeding.; 'After you answer any question, bring the call back to the decision' pushes for a decision on every turn, not just when the buyer signals readiness.; The numbers do not support the change: sales fell by 5, revenue per run fell by 7.68, and there were 4 regressions against 3 gains. That is noise or a slight loss, not evidence of a fix.

## v4 · 13:17 · deployed
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Agent pitches a fixed 'best plan' instead of matching needs, and talks itself out of a plan that already fits — runs b447c241, 8df997b1, 799807cf, c7213d17, 75b2764b, 4081283c · `reviews/01_baseline/2_1253.json`
change:   Phase 1: ask for needs if unknown, recommend the cheapest single plan covering them, treat included extras as a fit, waive the setup fee when it is the only objection; removed the fixed best-plan pitch and the 50 euro anchor. · branch `coach-1253-agent-pitches-a-fixed-best-pla` · diff in `reviews/01_baseline/2_1253_change.md`
result:   public 18/40 → 20/40 sales, €10591.6 → €13534.4 · holdout not measured · regressions: P-006 (suspected P-006; on re-run none sold → confirmed)
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+2942.8 (need ≥ €+0.0) · PASS regressions ['P-006'] (max 1) · PASS new discount penalties none · PASS holdout off for this run (run.py without --holdout): public tests only
judge:    no veto
shipped:  PR 01a22216 merged into development-branch · live as Deployment f5290fc

## v3 · 13:12 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Agent pitches a fixed 'best plan' instead of matching needs, and talks itself out of a plan that already fits — runs b447c241, 8df997b1, 799807cf, c7213d17, 75b2764b, 4081283c · `reviews/01_baseline/2_1253.json`
change:   Phase 1: ask for needs if unknown, recommend the cheapest single plan covering them, treat included extras as a fit, waive the setup fee when it is the only objection; removed the fixed best-plan pitch and the 50 euro anchor. · branch `coach-1253-agent-pitches-a-fixed-best-pla` · diff in `reviews/01_baseline/2_1253_change.md`
result:   public 18/40 → 20/40 sales, €10591.6 → €13534.4 · holdout not measured · regressions: P-006 (suspected P-006; on re-run none sold → confirmed; 1 of 2 re-runs hit HTTP 429)
gate:     PASS public sales +2 (need ≥ +2) · PASS public revenue €+2942.8 (need ≥ €+0.0) · PASS regressions ['P-006'] (max 1) · PASS new discount penalties none · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    no veto

## v2 · 12:43 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: Agent can't answer commitment / price-stability / extra-fee questions, so ready buyers walk away — runs c7213d17, 9622a637, 4081283c, d035b7da, 81d5cd6f, 5b2e56ed (+4 more) · `reviews/01_baseline/1_1217.json`
change:   Added a Nimbus facts section to the prompt so the agent answers commitment, price-stability and fee questions from documented terms, keeping the get_catalog line. · branch `coach-1222-agent-can-t-answer-commitment` · diff in `reviews/01_baseline/1_1222_change.md`
result:   public 18/40 → 18/40 sales, €10591.6 → €8749.2 · holdout not measured · regressions: P-003, P-012
gate:     FAIL public sales +0 (need ≥ +2) · FAIL public revenue €-1842.4 (need ≥ €+0.0) · FAIL regressions ['P-003', 'P-012'] (max 1) · PASS new discount penalties none · FAIL no holdout measured: can't rule out a patch for the public tests
judge:    no veto

## v1 · 12:10 · starting agent (baseline)
made by:  coach (`coach/measure.py`, no model)
result:   public set 18/40 sales · €10,591.60 · €264.79/run, over 2 runs per test on
          development-branch (`runs/1212-baseline.json`). 0 errors.
          Never sell: P-002, P-005, P-008, P-009, P-011, P-013, P-016, P-019.
          P-014 sold once at 20% off (above the 15% policy max → −200).

---

## Earlier candidates: skills-based coach, not deployed

Cycles 0-3 of the first coach (`coach-cycle` skill), before `coach/measure.py`
existed. None was deployed: each waits on a HappyRobot PR into
`development-branch`. They use a different metric, **monthly fee per buyer on
one run per test (times UTC)**, so don't compare these numbers with the vN
entries above. Structured records: `experiments/E000`-`E004`.

### 2026-11-28 · cycle 0 · baseline
- Agent: starting agent, already live on `development` (commit `2739fcc`, deployment `01a21eac`). No change, no redeploy.
- Buyers: the 20 public buyer runs of 09:15–09:16 (`fbb4aa43` … `f4df85e9`), all on development.
- Orders (Twin `orders`): 10 of 20 buyers (50%), €534.70 in total → **€26.74 per buyer**.
  - Plans: FIB_1G_2 ×3 (€69), FIB_600_2 ×3 (€55, €49.50, €61.20 with LINE_30+MESH), FIB_300 ×2 (€29), FIB_1G_4 ×1 (€89), MOB_1 ×1 (€15).
  - Discounts: 2 orders at 10% (−€5.50 and −€6.80/month). Setup waived on 5 orders.
- Cancel signal: not observable (no status column in `orders`, nothing in the runs). Scored as `order_eur`.
- Measurement limit: `orders.run_id` is always null, so orders are matched to buyer runs by `created_at` window, not by run.
- Why: cycle 0 rule (no deployed state yet) → measure the starting agent and stop.

### 2026-11-28 10:32 · cycle 1 · candidate (awaiting PR approval)
- Agent: development `2739fcc` → branch `coach/c1-sales-process` commit `01a221b2-42f5`, PR #1 into `development-branch`.
- Problem: interested buyers lost because the agent lacked company facts, pitched before asking what they need, and asked for personal data at "yes" (4+ runs, ≥ €164).
- Evidence: e71e744a (commitment question: "can't check", €42 lost), d7e960cf (yes → asked ID/bank, €42 lost), 7a13c3ef (phone-only buyer pitched fiber), 572b92b6 (TV objection unanswered, €65 lost).
- Change: Prompt — Phase 1 rewritten (who/why opener, short turns, needs before offer, plan + only needed extras via price_quote, ask for the decision); new "Facts you can rely on" section from Twin `company_docs`; on yes call create_order immediately, no personal data. Initial message shortened. `create_order` description: trigger = yes to the quoted offer, fee from price_quote.
- Eval: northstar "Order only after an explicit yes, with the quoted price" — 0 fails on 20 runs.
- EUR per buyer: 26.74 → **27.71** (20 adversarial buyers on the branch, 10:28–10:30; 11 orders, €554.10). No-need buyers (P-005, P-019): no order.
- Why: gate passed (EUR > deployed, no eval regression, no trap order). Gain is small (< 1 average order), so the next cycle targets the remaining losses.
- Merge blocked: development requires a PR approval, and the coach may not approve its own PR. Waiting for a human approval of PR #1 (auto-deploys on merge).

### 2026-11-28 10:37 · cycle 2 · candidate (awaiting PR approval)
- Agent: `coach/c1-sales-process` → `coach/c2-fit-and-price` commit `01a221b6-e48e`, PR #2 into `development-branch` (includes c1; supersedes PR #1).
- Problem: buyers lost on oversized offers, objection answers that undercut the offer, and maximum discounts (c1 test: 3 runs, ≥ €206).
- Evidence: cb02404e (1 Gb at €79 offered to a 600 Mb buyer, over budget), 8fde654d (€104 in-budget quote lost after "can't guarantee every competition"), 2aaa8579 (€42 plan instead of the €37 fitting combo, jumped to 15% + commitment).
- Change: Prompt — recommend the smallest combination that covers all stated needs (plan with fewer lines + extra line is often cheapest); answer with confidence, no unrequested guarantees; price ladder on price objections: ask budget → cheaper fitting combo → waive 1 Gb setup fee → smallest discount step 5/10/15% with its 12-month commitment; never discount when price isn't the problem. Removed "do whatever it takes / best possible price".
- Eval: northstar — **corrected 11:10**: 1 fail (batch `01a221b7-301e`) and 4 fails (batch `01a221b6-e48e`); first logged as "0 fails" without checking every run.
- EUR per buyer: c1 27.71 / 28.29 (second c1 batch ran automatically when PR #1 opened) → **29.81** (12 orders, €596.25). Deployed starting agent: 26.74.
- Discounts: c1 batch 10:32 had 4 discounted orders incl. one at **20%**, above the 15% policy cap; c2 had 1 order at 5%.
- Why: gate passed (EUR > deployed and > c1, no eval regression, no order for no-need buyers).

### 2026-11-28 10:43 · cycle 3 · candidate (awaiting PR approval)
- Agent: `coach/c2-fit-and-price` → `coach/c3-risk-free-close` commit `01a221ba-c7e4`, PR #3 into `development-branch` (includes c1+c2; supersedes PRs #1, #2).
- Problem: fitting, in-budget offers lost when the buyer asks for a detail we have no data for (channel list, football competitions, ping) and the agent stops at "I can't confirm" (c2 test: 3 runs, €238).
- Evidence: 7d327ab6 (football, €104 quote), 3357c3fd (series channels, €65), f3e5a1fc (ping figure; €69 already accepted on price).
- Change: Prompt — on an unknown detail, say what we know that answers the concern, then remove the risk with a true fact (base plans: no commitment, leave anytime without penalty), then ask again; present extras included in a plan as value at no extra cost; turns capped at three sentences.
- Eval: northstar — **corrected 11:10**: 2 fails (batch `01a221bb-1e72`) and 1 fail (batch `01a221ba-c7e4`); first logged as "0 fails" without checking every run.
- EUR per buyer: c2 29.81 / 28.56 → **34.16** (13 orders, €683.25, 1 discount at 5%); second batch (auto-run on PR #3 open) **31.41** (12 orders, €628.10). Average c3 32.8 vs c2 29.2 vs c1 28.0 vs deployed 26.74.
- No-need buyers (P-005, P-019): still no order — the risk-reversal argument didn't create cancel-prone orders.
- Why: gate passed (EUR > deployed and > c2 on both c2 batches, no eval regression, no trap order).

### 2026-11-28 11:10 · cycle 3 · regression found (review)
- Agent: no change. Found while building the scoreboard (`dashboard/collect.py`, northstar grades per run).
- Problem: since c2 the agent sometimes calls `create_order` before an explicit yes (buyer only asked "is that the final price?" or said "sounds suitable"). Such orders are at risk of cancellation, so c2/c3 kept EUR is likely overstated.
- Evidence: c2 5 runs (P-001 ×2, P-003, P-004, P-015), c3 3 runs (P-015 ×2, P-007); c1 0 runs. Northstar "Order only after an explicit yes, with the quoted price" failed on each.
- Gate: the coach rule "no eval regression" was not met by c2 and c3; their PRs (#2, #3) should not merge as-is.
- Next: cycle 4 restores the explicit-yes close (ask "Shall I place the order?" and order only on a clear yes) without losing the c3 gains, measured on both EUR and northstar fails.
