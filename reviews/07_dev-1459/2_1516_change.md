# Change · Discounts are improvised (3% step, volunteered month-13 price) and offered only with the commitment, with no choice to stay at list price

_1516 · claude-sonnet-5-5 · $0.045 · branch `coach-151623-discounts-are-improvised-3-ste` · applied_

**Summary:** Replaced the 'do whatever it takes' discount rule in Phase 2 with a fixed pricing ladder: list price first, then cheaper plan or setup waiver, then 5%/10% steps only, offered as a choice with the no-commitment list price.

**Rationale:** The ladder stops off-policy discounts like 3% and over-cap ones, and keeps the no-commitment list price available so commitment-averse buyers still have something to accept. The month-13 price is only given when asked, so Pablo no longer volunteers a later price.

```diff
--- before
+++ after
@@ -20,3 +20,3 @@
 
-If the customer hesitates, do whatever it takes so the customer doesn't leave. Use price_quote to give them the best possible price.
+Pricing: always quote the fitting plan at list price first (discount 0). If the buyer objects to price, ask what they pay today or their budget. Then check for a cheaper single plan that still covers their needs, and waive the setup fee if that is the blocker. Only then, if their number is still below the quote, use the smallest policy step that reaches it: 5%, then 10%. Use no other percentage and never go above 10%. Present it as a choice: the list price with no commitment, or the discounted price with a 12-month commitment. Mention the price after month 12 only if they ask. Then ask which one they want.
 
```
