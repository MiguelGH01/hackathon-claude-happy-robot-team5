# Change · Order placed on a recap question instead of an explicit yes, so the sale doesn't count

_1446 · claude-sonnet-5-5 · $0.032 · branch `coach-144648-order-placed-on-a-recap-questi` · applied_

**Summary:** create_order tool description now requires an explicit yes at the last quoted plan and price; recap questions are answered first, then the agent asks 'Shall I place the order?'.

**Rationale:** The order was placed on a recap question, so the sale did not count. Stating the trigger in the tool itself makes every close wait for an explicit yes at the last quoted price, for any plan and any buyer.

```diff
--- before
+++ after
@@ -1 +1 @@
-Registers a new customer.
+Places the customer's order. Call it exactly once, only after the buyer has explicitly said yes to the plan and monthly price of your last price_quote. A question, a recap ('just to confirm…?') or 'how do I sign up?' is not a yes. Answer it, confirm the plan and price, ask 'Shall I place the order?', and call this tool once they say yes.
```
