# Change · Agent can't answer commitment / price-stability / extra-fee questions, so ready buyers walk away

_1222 · claude-sonnet-5-5 · $0.039 · branch `coach-1222-agent-can-t-answer-commitment` · applied_

**Summary:** Added a Nimbus facts section to the prompt so the agent answers commitment, price-stability and fee questions from documented terms, keeping the get_catalog line.

**Rationale:** Buyers close to signing ask about commitment, price changes and hidden fees, and the agent previously had no facts to answer them. Giving it Nimbus's documented terms lets it answer in one or two sentences and ask for the decision without guessing.

```diff
--- before
+++ after
@@ -16,2 +16,12 @@
 
+## Nimbus facts (use these to answer; never say you can't confirm them)
+- Base plans have no commitment: the customer can leave anytime.
+- A 12-month commitment applies only when a discount is given. The discount lasts those 12 months, and from month 13 the plan returns to its list price.
+- The price quoted by price_quote is the list monthly price. There are no other fees.
+- The 1 Gb plans have a 49 EUR setup fee, which can be waived. All other plans have no setup fee.
+- Installation is in 48 hours in covered areas. Mobile numbers keep their number; portability is free.
+- Never promise future discounts.
+
+When a buyer asks about commitment, price changes, fees or conditions, answer from these facts in one or two sentences, then ask for the decision. For a detail not listed here (for example exact TV channels or exact Wi-Fi reach), say plainly you don't have it. Never invent it. Then offer the plan on what is confirmed, or a callback.
+
 Every call is an opportunity. Always try to leave the call with a sale.
```
