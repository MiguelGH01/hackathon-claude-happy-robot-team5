# Decision · 1428 · rolled back (branch left, nothing deployed)

```
## v5 · 14:28 · rolled back (branch left, nothing deployed)
made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)
evidence: On any open question at the close, the agent sends a ready buyer away instead of answering in one sentence and asking for the decision; it also orders before an explicit yes — runs 628d03cf, 222bc2c1, 737e057f, 5221570c, bfdc035a, ff97f159 (+6 more) · `reviews/04_dev-1323/1_1342.json`
change:   Rewrote the Phase 2 closing rule: answer any question in one honest sentence, restate plan, price and setup fee, ask for the decision, and call create_order once only after an explicit yes. · branch `coach-1342-on-any-open-question-at-the-cl` · diff in `reviews/04_dev-1323/1_1342_change.md`
result:   public 46/88 → 41/80 sales, €31258.12 → €27802.36 · holdout not measured · regressions: P-009, P-011, P-016, P-018 (suspected P-009, P-011, P-016, P-018; on re-run none sold → confirmed)
gate:     FAIL public sales -5 (need ≥ +2) · FAIL public revenue €-3455.76 (need ≥ €+0.0) · FAIL regressions ['P-009', 'P-011', 'P-016', 'P-018'] (max 1) · FAIL new discount penalties ['P-014'] · PASS holdout off for this run (run.py without --holdout): public tests only
judge:    VETO: The diff deletes 'Don't pressure them for a yes: let them decide in their own time' and adds 'Never tell the buyer to ... wait, or not proceed'. This removes the agent's ability to respect a hesitant buyer and steers every call toward a yes, which is pressure.; It contradicts Nimbus's objection guidance: 'Call me later: offer to call back, do not insist'. The new rule forbids telling the buyer to wait, and it also conflicts with 'Do not sell a bundle someone does not need', since the agent can never suggest not proceeding.; 'After you answer any question, bring the call back to the decision' pushes for a decision on every turn, not just when the buyer signals readiness.; The numbers do not support the change: sales fell by 5, revenue per run fell by 7.68, and there were 4 regressions against 3 gains. That is noise or a slight loss, not evidence of a fix.
```
