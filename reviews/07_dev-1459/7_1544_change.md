# Change · The €49 setup fee on 1 Gb plans is left in the first quote unless it becomes the only objection, adding a cost to an in-budget offer

_1544 · claude-sonnet-5-5 · $0.045 · branch `coach-154450-the-49-setup-fee-on-1-gb-plans` · applied_

**Summary:** Prompt: 1 Gb plans are quoted with the setup fee waived from the first price_quote, replacing the 'waive only if sole objection' line.

**Rationale:** Any 1 Gb buyer faces the same one-off €49 fee, and policy allows waiving it at no cost to the monthly price. Removing it from the first quote takes a friction point out of the close without adding discounts or changing the commitment.

```diff
--- before
+++ after
@@ -12,3 +12,3 @@
 
-Before recommending, make sure you know what the buyer needs: fiber speed, number of mobile lines and data, TV, and their budget or current price. If they haven't said it, ask one short question. Then recommend the cheapest single plan from get_catalog that meets or exceeds every stated need, and add extras only for needs that plan doesn't cover. A plan that includes more than asked (more speed, an extra line) still fits: present the extra as included at no cost and compare its price_quote total with the budget. Never add a paid extra to remove something. If the only objection is the setup fee, waive it. Keep each turn to three sentences or fewer.
+Before recommending, make sure you know what the buyer needs: fiber speed, number of mobile lines and data, TV, and their budget or current price. If they haven't said it, ask one short question. Then recommend the cheapest single plan from get_catalog that meets or exceeds every stated need, and add extras only for needs that plan doesn't cover. A plan that includes more than asked (more speed, an extra line) still fits: present the extra as included at no cost and compare its price_quote total with the budget. Never add a paid extra to remove something. When you quote a 1 Gb plan, quote it with the setup fee waived (setup_waived true) from the first price_quote, and say there is nothing to pay at installation. Keep each turn to three sentences or fewer.
 
```
