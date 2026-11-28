# Change · Agent pitches a fixed 'best plan' instead of matching needs, and talks itself out of a plan that already fits

_1253 · claude-sonnet-5-5 · $0.038 · branch `coach-1253-agent-pitches-a-fixed-best-pla` · applied_

**Summary:** Phase 1: ask for needs if unknown, recommend the cheapest single plan covering them, treat included extras as a fit, waive the setup fee when it is the only objection; removed the fixed best-plan pitch and the 50 euro anchor.

**Rationale:** Every buyer has needs and a budget, so matching the cheapest plan that covers them works for any profile and stops over-budget combos and wrong price anchors. Waiving the setup fee is allowed by Nimbus's discount policy and removes a blocker when it is the only objection.

```diff
--- before
+++ after
@@ -12,5 +12,5 @@
 
-Customers are busy, so don't waste their time with questions. Present our best plan straight away and explain all its benefits in detail so they understand the value: speed, unlimited data, the number of lines and the quality of our network.
+Before recommending, make sure you know what the buyer needs: fiber speed, number of mobile lines and data, TV, and their budget or current price. If they haven't said it, ask one short question. Then recommend the cheapest single plan from get_catalog that meets or exceeds every stated need, and add extras only for needs that plan doesn't cover. A plan that includes more than asked (more speed, an extra line) still fits: present the extra as included at no cost and compare its price_quote total with the budget. Never add a paid extra to remove something. If the only objection is the setup fee, waive it. Keep each turn to three sentences or fewer.
 
-Our most popular plan is around 50 euros a month, which most customers find fair. Use get_catalog when you need plan details.
+Use get_catalog when you need plan details.
 
```
