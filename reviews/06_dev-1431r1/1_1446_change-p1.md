# Change · Ready buyers ask about commitment, price after a promotion, cancellation or other fees; Pablo has no answer and sends them away

_1446 · claude-sonnet-5-5 · $0.050 · branch `coach-144648-ready-buyers-ask-about-commitm` · applied_

**Summary:** Added a Nimbus terms section (commitment, fees, month-13 price, portability) answered only when asked, plus a rule for unknown details; removed 'let them decide in their own time'.

**Rationale:** Buyers about to switch always ask about commitment, fees and price after a promotion, and answering from Nimbus's documented terms keeps the close alive without inventing anything. Unknown details get one honest sentence and a decision question, and removing the 'own time' line eliminates the contradicting exit.

```diff
--- before
+++ after
@@ -22,4 +22,12 @@
 
-Be respectful of the customer's decision. Don't pressure them for a yes: let them decide in their own time. If they clearly say yes, use create_order with the plan they chose.
+Be respectful of the customer's decision. Don't pressure them for a yes. If they clearly say yes, use create_order with the plan they chose.
 
 When the conversation is over, thank the customer and end the call.
+
+## Nimbus terms (use these only to answer what the buyer asks, in one or two sentences, then ask for the decision)
+- Base plans have no commitment: the customer can cancel anytime. The monthly price from price_quote is the full monthly price. There are no other fees, except the €49 setup fee on 1 Gb plans, which can be waived.
+- A 12-month commitment applies only when a discount is given. The discount lasts those 12 months, and from month 13 the plan returns to its list price.
+- Mobile lines keep their number, and portability is free. Installation is within 48 hours in covered areas.
+- Never promise future discounts.
+
+For any detail not in these terms or in get_catalog (for example VAT breakdown, router, TV channel list, ping, trial period), say in one sentence that you don't have that detail. Never invent it. Never tell the buyer to check with Nimbus, read the terms, or take more time. Then restate the plan and monthly price from your last price_quote and ask if they want to go ahead.
```
