# Experiments index

Format and rules: `README.md`. EUR is kept EUR per buyer on the 20 public buyers.
"No clear yes" counts orders placed without the buyer's explicit agreement
(northstar fails), which are a cancel risk.

| ID | Title | Branch | Status | EUR / buyer (batches) | No clear yes | Verdict | Next |
|---|---|---|---|---|---|---|---|
| [E000](E000-baseline.md) | Starting agent baseline | development-branch | deployed | 26.74 | 0 | kept | E001 |
| [E001](E001-sales-process.md) | Needs, facts and close | coach/c1-sales-process | candidate (PR #1) | 27.71 / 28.29 | 0 / 0 | inconclusive | E002 |
| [E002](E002-fit-and-price.md) | Fitting offer and price ladder | coach/c2-fit-and-price | candidate (PR #2) | 29.81 / 28.56 | 1 / 4 | regression | E003 |
| [E003](E003-risk-free-close.md) | Risk-free close | coach/c3-risk-free-close | candidate (PR #3) | 34.16 / 31.41 | 2 / 1 | regression | E004 |
| [E004](E004-explicit-yes-close.md) | Explicit-yes close | not created yet | proposed | – | – | – | – |

Current best safe candidate: **E001** (no regression; gain within noise).
Highest EUR: **E003**, blocked by the explicit-yes regression. E004 is meant to fix it.
