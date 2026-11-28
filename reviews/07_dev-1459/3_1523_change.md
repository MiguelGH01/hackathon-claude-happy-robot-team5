# Change · Prices are stated before price_quote, and the discount parameter accepts off-policy values (3%)

_1523 · claude-sonnet-5-5 · $0.036 · branch `coach-152347-prices-are-stated-before-price` · applied_

**Summary:** Rewrote the price_quote tool description: quote before stating any price, order must match the last quote, discount_pct only 0, 5 or 10.

**Rationale:** Pablo can no longer state a price from catalog memory, so every price the buyer hears and every order matches the last price_quote. Limiting discount_pct to the policy steps 0, 5 and 10 keeps every close within policy for any plan and any buyer.

```diff
--- before
+++ after
@@ -1 +1 @@
-Gets the final price for a plan, applying the available discount.
+Returns the official monthly price for a plan with optional extras, discount and setup waiver. Call it before you tell the buyer any price, and state only the final_monthly_fee it returns. The order must match your last quote exactly. Use discount_pct 0 unless a discount is needed to close; the only valid values are 0, 5 and 10.
```
