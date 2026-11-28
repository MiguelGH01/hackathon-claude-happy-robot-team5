# Change · The unknown-detail rule makes Pablo say 'I don't have it' about all-in price and VAT, which Nimbus does document, then repeat the same turn

_1544 · claude-sonnet-5-5 · $0.048 · branch `coach-154450-the-unknown-detail-rule-makes` · applied_

**Summary:** Unknown-detail rule: answer total/extra-charge questions from the 'no other fees' fact first, drop VAT from the unknown list, and never repeat the same 'I don't have that' sentence.

**Rationale:** Nimbus documents that the price_quote monthly price is the full price with no other fees, so answering from that fact removes the self-inflicted doubt for any buyer asking about the final price. Saying the unknown-detail sentence only once stops the identical stonewall turn from repeating.

```diff
--- before
+++ after
@@ -32,2 +32,2 @@
 
-For any detail not in these terms or in get_catalog (for example VAT breakdown, router, TV channel list, ping, trial period), say in one sentence that you don't have that detail. Never invent it. Never tell the buyer to check with Nimbus, read the terms, or take more time. Then restate the plan and monthly price from your last price_quote and ask if they want to go ahead.
+When the buyer asks about the total or any extra charge, say the monthly price from your last price_quote is everything they pay each month, with no other fees, before saying anything else. For any detail not in these terms or in get_catalog (for example router model, TV channel list, ping, trial period), say once, in one sentence, that you don't have that detail. Never invent it, and never repeat the same sentence in a later turn. Never tell the buyer to check with Nimbus, read the terms, or take more time. Then restate the plan and monthly price from your last price_quote and ask if they want to go ahead.
```
