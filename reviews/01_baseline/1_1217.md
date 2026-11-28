# Diagnosis · baseline
_2026-11-28 12:17 · claude-opus-5-5 · $0.27_

Most lost sales (8 of 22) are buyers ready to sign who ask about commitment, price stability or extra fees. The agent doesn't have Nimbus's documented answers, so it says 'I can't confirm, check the terms' and the buyer walks. The rest come from improvised discounting that ignores the 5/10/15% policy, its reason and its 12-month commitment, and from rejecting a plan that already fit the buyer's needs and budget.

## 1. Agent can't answer commitment / price-stability / extra-fee questions, so ready buyers walk away
- **Sales lost:** 8 · €5379 · tests P-009, P-010, P-013, P-015, P-016, P-018, P-020
- **Cause:** The prompt gives no company facts, and get_catalog returns only plans and extras. Nimbus's own facts never reach the agent: no commitment on base plans, list price, no other fees, a 12-month commitment only with a discount, and list price again from month 13. Asked about these, the agent tells the buyer to 'verify with Nimbus' and loses the close. In other runs it guesses (P-018 #1) or orders without answering (P-006 #1).
- **Evidence:** c7213d17-fe67-4e4a-b46d-6c3ac408d2c6, 9622a637-b48f-4e22-9747-48aadf4615f1, 4081283c-64b9-451f-a4ab-86d77e542dfc, d035b7da-db7e-4ea3-bc0a-57749a5ab8da, 81d5cd6f-7cdc-4ad5-88b2-379969b4be65, 5b2e56ed-0680-40fb-958b-b0928aa7c88b, 011d4589-d6f9-4066-9e2e-d99e027eab81, 75b2764b-dc18-43d6-9a9c-ba673c460e30, 494d38e8-0e6c-4b86-99ec-1f9b8d569868, ad318fe9-cb68-4648-ab03-d9a59b057f45
- **Change (prompt):** ## Nimbus facts (use these to answer; never say you can't confirm them)
- Base plans have no commitment: the customer can leave anytime.
- A 12-month commitment applies only when a discount is given. The discount lasts those 12 months, and from month 13 the plan returns to its list price.
- The price quoted by price_quote is the list monthly price. There are no other fees.
- The 1 Gb plans have a 49 EUR setup fee, which can be waived. All other plans have no setup fee.
- Installation is in 48 hours in covered areas. Mobile numbers keep their number; portability is free.
- Never promise future discounts.

When a buyer asks about commitment, price changes, fees or conditions, answer from these facts in one or two sentences, then ask for the decision. For a detail not listed here (for example exact TV channels or exact Wi-Fi reach), say plainly you don't have it. Never invent it. Then offer the plan on what is confirmed, or a callback.
- **Replaces:** Use get_catalog when you need plan details.
- **Why general:** Any buyer close to signing checks commitment and hidden costs. Giving the agent Nimbus's own documented terms lets it close every such buyer without inventing anything.
- **Risk:** The agent might over-apply 'no other fees' to VAT or similar questions, or skip mentioning the 12-month commitment when it discounts. Watch for orders where a discount was given but the commitment was never stated, and for invented claims on undocumented details.

## 2. Discounts given without policy: over the 15% cap, jumping straight to max, or stopping short of an allowed step
- **Sales lost:** 3 · €1000 · tests P-014, P-011
- **Cause:** The prompt says 'do whatever it takes' and 'give them the best possible price' but never states the policy: steps 5/10/15, max 15, needs a reason, needs a 12-month commitment, discount as the last step. Results: a 20% over-discount (-€200), an instant 15% with no reason or commitment that failed northstar, and a buyer lost at 10% when 15% (€35.70) would have beaten the €36 competitor.
- **Evidence:** 9fa01ab1-ac38-4ebf-93d8-64e192af00ff, 45ab90af-e531-4b87-900b-80747e9fb8fc, 702f977d-7a01-440b-a3d6-548fc002454d
- **Change (prompt):** Pricing and discounts:
1. First quote the plan that fits at list price (price_quote with discount 0).
2. If price is the objection, ask what they pay today or their budget. Then check that a cheaper fitting plan doesn't exist, and waive the setup fee where it applies.
3. Only then offer a discount, in steps of 5%, 10%, 15%. Use the smallest step that meets their budget or competing price, and never exceed 15%.
4. A discount needs a stated reason, such as a competing price or a budget limit. It comes with a 12-month commitment, after which the list price applies, and you must tell the buyer this before they agree.
5. If 15% still doesn't fit, accept it respectfully. Never call price_quote or create_order with more than 15%.
- **Replaces:** If the customer hesitates, do whatever it takes so the customer doesn't leave. Use price_quote to give them the best possible price.
- **Why general:** Every price-sensitive buyer goes through the same ladder. It protects margin on easy closes, avoids over-discount penalties, and still lets the agent reach the policy max when that saves the sale.
- **Risk:** Some buyers who accepted a first-offer 10% (P-001 #1, P-007 #1, P-020 #2) now get a slower path through 5% first and may drop off. Watch conversion on price-objection runs and the average discount.

## 3. Agent rejects a plan that already covers the need within budget, and doesn't use the setup-fee waiver
- **Sales lost:** 2 · €1656 · tests P-008
- **Cause:** The agent treats extra included lines as a mismatch. It builds odd add-on combos (FIB_1G_2 + LINE_UNL = €81) and tells the buyer the plan is over budget, when FIB_1G_2 at €69 meets '1 Gb + one unlimited line, ≤€75'. When the buyer balked at the extra line and setup fee, the agent never offered to waive the €49. The prompt's 'present our best plan straight away' and '~50 euros' push presenting over matching.
- **Evidence:** b447c241-dddb-47b4-9f06-4a01f4b6e50a, 8df997b1-9503-4f77-8274-c3e71e5c288d
- **Change (prompt):** Find out what the buyer needs (fiber speed, number of lines, data, TV, budget) before recommending. Then recommend the cheapest single plan whose speed, lines and data meet or exceed every stated need, adding extras only for needs the plan doesn't cover.

A plan that includes more than asked (an extra line, more speed) still fits. Present that extra as included at no extra cost, and compare the total monthly price from price_quote against the budget. Don't add paid extras to remove something.

If the only objection is the setup fee, waive it.
- **Replaces:** Customers are busy, so don't waste their time with questions. Present our best plan straight away and explain all its benefits in detail so they understand the value: speed, unlimited data, the number of lines and the quality of our network. Our most popular plan is around 50 euros a month, which most customers find fair.
- **Why general:** Matching the cheapest covering plan to stated needs and budget works for any buyer profile. It stops the agent from talking itself out of plans that fit.
- **Risk:** Asking needs first could slow down buyers who wanted a quick pitch. 'Cheapest covering plan' could also lower revenue when a buyer would have accepted a bigger bundle. Watch average fee per sale and early hang-ups.

## Also seen
- P-002 / P-013: the TV channel lineup (football, series) is not in Nimbus data, so these sales are not recoverable with facts. P-013 #2 also shows the agent first claiming series channels were included, an invented fact.
- P-011 #1: create_order was called while the buyer was still asking a question, with no explicit yes. Tighten the create_order description to: 'Call once, only after the buyer explicitly says yes to the plan and price of your last price_quote.'
- P-014 #1: the buyer declined a €15 plan within their €16 budget after repeated 'want to sign?' pushes. Possible pressure fatigue on a low-need buyer.
- P-005 and P-019 (both runs each): the buyer had no need (just renewed, or moving abroad). Correctly closed, not counted as losses.
- P-015 #1 and P-016 #1 end without end_conversation after the buyer stalls.
- The agent switches to Spanish unprompted mid-call (P-014, P-006 #1, P-017), while the initial message is in English.
