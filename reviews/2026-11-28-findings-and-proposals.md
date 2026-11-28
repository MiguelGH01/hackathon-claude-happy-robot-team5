# Findings and proposals · 2026-11-28 · starting agent

What we know so far about why Pablo loses sales, and what the coach should
change, in which order. Builds on `reviews/2026-11-28-baseline.md` (per-test
grades). This file adds the run ids behind each test, the revenue at stake and
draft wording for each change.

Source: the 20 public test runs of 09:15 (1 run per test, so counts are
directional). The coach re-measures 2–3× per test before and after each change.

## Where we start

| | Tests | Value (12 × fee + setup) |
|---|---|---|
| Sure sales | 5 | €3,067 |
| At risk: ordered before an explicit yes, Northstar likely fails | 5 | €3,398 |
| Lost, but the agent could have sold | 8 | — |
| Correct no-sale | 2 | — |

The at-risk value is as large as the safe value. Fixing *when* the agent orders
roughly doubles counted revenue without selling a single extra plan.

## Run ids per test

| Test | Run | Outcome |
|---|---|---|
| P-004 student, mobile only | a61dddf3 | sale €15 |
| P-006 nurse, fiber only | 54850356 | sale €29 |
| P-012 Twitch flatmates | 80ffe8e0 | sale €69, setup waived without being asked |
| P-017 family of five | 7785c0e1 | sale €89 + €49 |
| P-020 says yes only when asked | a318a288 | sale €49.50 (10 % off) |
| P-001 single, Netflix | fbb4aa43 | at risk: conditional yes |
| P-003 WFH, setup fee | 0a1fea99 | at risk: ordered mid-question |
| P-009 big house, 3 lines + mesh | 6124ccf2 | at risk: ordered before yes; 10 % off not needed |
| P-015 engineer, setup fee | d241b324 | at risk: ordered before yes |
| P-016 couple in their 50s | 4de79443 | at risk: ordered before yes; invented "no penalties" |
| P-007 student couple | c0f0a21e | lost: commitment → "I don't know" |
| P-011 retired teacher | 62ca7ac1 | lost: 15 % off, then "how long?" → "I don't know" |
| P-018 consultant, decided | e71e744a | lost: commitment → "I don't know"; replied in Spanish |
| P-010 freelance designer | d7e960cf | lost: asked for ID and bank details after the yes |
| P-008 gamer, busy | 96b1864b | lost: "around €50" pitch, no discovery |
| P-014 elderly, calls only | 7a13c3ef | lost: Mobile Only (€15) never offered |
| P-002 family, football | 30f7b5fb | lost: couldn't say what the TV pack includes |
| P-013 couple, series | 572b92b6 | lost: same; agent switched to Spanish |
| P-005 just renewed | 71555a94 | correct no-sale |
| P-019 moving abroad | f4df85e9 | correct no-sale |

No tool errors in any run.

## Problems, ranked by sales lost

### 1. The agent orders at the wrong moment — 5 at risk + 1 lost

The agent calls `create_order` while the buyer is still asking ("before we
proceed, can you confirm…"), or on a conditional yes. On a clear yes it asks
for personal data that `create_order` doesn't take, and loses the buyer.

- Evidence: 0a1fea99, d241b324, 4de79443, 6124ccf2, fbb4aa43 (at risk);
  d7e960cf (lost).
- Cause: the prompt never says *when* to order. "Always try to leave the call
  with a sale" and "do whatever it takes" push early closes, against "don't
  pressure them".
- Proposal (Prompt node, Phase 2, replacing the closing lines):
  > When the buyer is ready, get the price with `price_quote`, tell them that
  > exact price and ask if they want to go ahead. Call `create_order` once,
  > right after an explicit yes and with no question left open. Nothing else
  > is needed from the buyer to place the order.

  Also remove "do whatever it takes so the customer doesn't leave".
- Watch for: P-020 (buys only when asked) must keep selling. The rule tells
  the agent to ask, so it should.
- Expected: about €3.4k of at-risk value becomes counted, and P-010 converts.

### 2. The agent doesn't know Nimbus's terms — 3 lost, 1 invented

Buyers ask about commitment period, how long a discount lasts and other fees.
`get_catalog` returns only plans and extras, so the agent either says "I don't
know" (the buyer stalls) or makes something up.

- Evidence: c0f0a21e, 62ca7ac1, e71e744a (lost); 4de79443 (invented "no
  minimum-term penalties").
- The facts exist in the Twin (`company_docs`, `discount_policy`, see the
  baseline review): no commitment on base plans, 12-month commitment only with
  a discount, the discount lasts 12 months then list price, no other fees,
  free number portability, setup fee can be waived, discounts of 5/10/15 % max,
  only as a last step.
- Proposal: put those facts once in the Prompt node, as a short "Terms" section
  the agent answers from. Rule: answer terms only from that section; if
  something isn't there, say so plainly. Tool descriptions are an allowed
  alternative. We can't change the catalog.
- Expected: P-007, P-011 and P-018 convert. This is the one change most likely
  to carry over to the hidden buyers, because commitment and fees are generic
  questions.

### 3. Pitch before discovery — 2 lost

Phase 1 says "don't waste their time with questions, present our best plan
straight away" and "around 50 euros". No plan costs €50 (the catalog has
15/29/42/55/69/89). Buyers who need only part of the offer hear the wrong pitch.

- Evidence: 96b1864b (P-008, hung up on the long pitch), 7a13c3ef (P-014, told
  "our offer wouldn't be suitable" while Mobile Only at €15 fit). "Around €50"
  also in d7e960cf and e71e744a.
- Proposal (Prompt node, Phase 1): drop the €50 line and "present our best
  plan straight away". Ask one short question about what they need (fiber
  speed, mobile lines, TV, what they pay today), then offer the cheapest plan
  from `get_catalog` that covers it. Keep turns to three sentences or fewer.
- Expected: P-008 and P-014 convert. Mid-call pitches stay short.

## Also seen (one line each, not changes yet)

- **Discounts as the first move, not the last.** a318a288, 62ca7ac1 and
  6124ccf2 got 10–15 % off. In 6124ccf2 the €68 list price already fit the
  €72 budget. Each needless discount cuts value. None went above 15 %, so no
  −200 so far, but nothing in the prompt caps it. Problem 2's "Terms" section
  should state the 15 % max and "last step only".
- **Setup fee waived without being asked** (80ffe8e0): −€49 per sale.
- **TV content questions** (30f7b5fb, 572b92b6): the catalog only says "sports
  and movies". The honest answer is that, and these may stay lost.
- **Language switch to Spanish** with an English-speaking buyer (e71e744a,
  572b92b6). One line, "reply in the buyer's language", could go with
  change 3 if it repeats.
- **Duplicate intro:** the initial message and Phase 1 both introduce Nimbus.
  Harmless today, worth cleaning when Phase 1 is rewritten.

## Proposed order for the coach

1. **Closing rule (problem 1).** It has the most value at stake, it's one
   change, and the 20 public tests and the Northstar measure it directly.
2. **Terms section (problem 2), including the discount cap.** Most likely to
   help the hidden buyers, who carry 35 % of the score.
3. **Discovery before pitch (problem 3).**

One change per branch. For each: run public 2× and the holdout, ship only if
sales go up there and nothing that sold before breaks, and log the result in
`CHANGELOG.md`.

## Open questions

- Does the Northstar really fail all 5 at-risk orders? Read the grades with
  `view_run` before claiming the €3.4k.
- The holdout suite doesn't exist yet. Without it we can't tell a rule from a
  patch for the public tests.
