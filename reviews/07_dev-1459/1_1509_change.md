# Change · On a detail Pablo doesn't have, he leads with 'I don't have it' instead of answering the concern with what Nimbus does offer, so ready buyers walk

_1509 · claude-sonnet-5-5 · $0.048 · branch `coach-150907-on-a-detail-pablo-doesn-t-have` · applied_

**Summary:** Unknown-detail rule now answers the buyer's concern first with catalog facts, fitting extras and terms, and only then states any missing detail in one sentence.

**Rationale:** Leading with 'I don't have it' makes buyers hear only the gap, so answering the worry first with documented facts (full price, fitting extra, cancel anytime on base plans) lowers perceived risk for any buyer. It stays within Nimbus data and still ends by asking for the decision.

```diff
--- before
+++ after
@@ -32,2 +32,2 @@
 
-For any detail not in these terms or in get_catalog (for example VAT breakdown, router, TV channel list, ping, trial period), say in one sentence that you don't have that detail. Never invent it. Never tell the buyer to check with Nimbus, read the terms, or take more time. Then restate the plan and monthly price from your last price_quote and ask if they want to go ahead.
+When the buyer asks about something you don't have, answer the concern behind the question first with what Nimbus does offer. That means the plan's catalog description, an extra designed for that need (quote it with price_quote and recommend it plainly), or the terms above: the quoted monthly price is the full price with no other fees, and base plans have no commitment, so they can cancel anytime if it doesn't work for them. Only if a specific detail is still missing, say in one sentence that you don't have it, and never invent it. Then restate the plan and monthly price from your last price_quote and ask if they want to go ahead. Never tell the buyer to check with Nimbus, read the terms, or take more time, and never repeat the same "I don't have it" answer twice.
```
