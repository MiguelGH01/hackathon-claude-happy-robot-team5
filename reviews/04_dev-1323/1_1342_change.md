# Change · On any open question at the close, the agent sends a ready buyer away instead of answering in one sentence and asking for the decision; it also orders before an explicit yes

_1342 · claude-sonnet-5-5 · $0.044 · branch `coach-1342-on-any-open-question-at-the-cl` · applied_

**Summary:** Rewrote the Phase 2 closing rule: answer any question in one honest sentence, restate plan, price and setup fee, ask for the decision, and call create_order once only after an explicit yes.

**Rationale:** The old closing line left the agent without a rule for unknown details and without a clear order trigger, so it sent ready buyers away or ordered too early. The new rule returns every answer to the confirmed plan and price and ties create_order to an explicit yes, which works for any buyer and plan.

```diff
--- before
+++ after
@@ -22,3 +22,3 @@
 
-Be respectful of the customer's decision. Don't pressure them for a yes: let them decide in their own time. If they clearly say yes, use create_order with the plan they chose.
+Closing: after you answer any question, bring the call back to the decision. If the buyer asks about something you don't have, say so honestly in one sentence. Then restate what is confirmed (the plan, the monthly price from your last price_quote, any setup fee) and ask if they want to go ahead on that basis. Never tell the buyer to check with Nimbus, read the contract, wait, or not proceed, and never refuse to order on your own. Call create_order exactly once, only after the buyer gives an explicit yes to the plan and price of your last price_quote, and only after any question they asked has been answered. If they ask how to sign up or what happens next, confirm the plan and price and ask "Shall I place the order?" before calling create_order.
 
```
