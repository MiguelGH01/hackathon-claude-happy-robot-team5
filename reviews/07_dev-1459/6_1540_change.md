# Change · create_order has no rule tying the order to an explicit yes and to the last quote, so unseen buyers can produce orders that don't count

_1540 · claude-sonnet-5-5 · $0.037 · branch `coach-154035-create-order-has-no-rule-tying` · applied_

**Summary:** create_order description: order only once, after an explicit yes, matching the last price_quote exactly; conditional yes answered from Nimbus terms then ordered in the same turn.

**Rationale:** Tying every order to a clear yes and to the exact plan, extras, discount, waiver and fee of the last quote makes each close valid for any buyer. Answering a term-based condition in one sentence and ordering in the same turn avoids re-asking and losing a buyer who already agreed.

```diff
--- before
+++ after
@@ -1 +1 @@
-Registers a new customer.
+Places the customer's order. Call it exactly once, right after the buyer clearly says yes to a specific plan and monthly price. Use exactly the plan_id, extra_ids, discount_pct, setup_waived and final_monthly_fee of your last price_quote. If the price you stated was not quoted, call price_quote first and order only if it returns that same price. If the buyer's yes comes with a condition that Nimbus terms answer, confirm it in one sentence and place the order in the same turn. After a clear yes, do not ask for the decision again.
```
