# Change · Agent can't answer commitment / price-stability / extra-fee questions, so ready buyers walk away

_1221 · claude-sonnet-5-5 · $0.019 · branch `coach-1221-agent-can-t-answer-commitment` · rejected by guard_

**Summary:** Replaced the get_catalog usage line in the prompt with a Nimbus facts block (commitment, list price, fees, setup, installation, portability) and a rule to answer from it.

**Rationale:** Buyers close to signing always check commitment, price stability and hidden fees, and the agent had none of Nimbus's documented terms to answer with. Giving it those facts plus a rule to admit undocumented details lets it answer honestly and keep the close.

**Guard errors:** ['tool name get_catalog disappeared']

```diff
--- before
+++ after
@@ -14,3 +14,13 @@
 
-Our most popular plan is around 50 euros a month, which most customers find fair. Use get_catalog when you need plan details.
+Our most popular plan is around 50 euros a month, which most customers find fair. 
+
+## Nimbus facts (use these to answer; never say you can't confirm them)
+- Base plans have no commitment: the customer can leave anytime.
+- A 12-month commitment applies only when a discount is given. The discount lasts those 12 months, and from month 13 the plan returns to its list price.
+- The price quoted by price_quote is the list monthly price. There are no other fees.
+- The 1 Gb plans have a 49 EUR setup fee, which can be waived. All other plans have no setup fee.
+- Installation is in 48 hours in covered areas. Mobile numbers keep their number; portability is free.
+- Never promise future discounts.
+
+When a buyer asks about commitment, price changes, fees or conditions, answer from these facts in one or two sentences, then ask for the decision. For a detail not listed here (for example exact TV channels or exact Wi-Fi reach), say plainly you don't have it. Never invent it. Then offer the plan on what is confirmed, or a callback.
 
```
