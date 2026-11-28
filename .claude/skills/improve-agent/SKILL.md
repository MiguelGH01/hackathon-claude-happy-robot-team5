---
name: improve-agent
description: The reviewer's playbook for changing the HappyRobot sales agent - takes a problem backed by runs (from analyze-runs or triage-run), forks a branch from development-branch, makes one change, reruns the public tests and the holdout suite, and merges + deploys only if it sells more and breaks nothing, logging every outcome in CHANGELOG.md. Use only inside the coach; Claude Code and the team never run it by hand against the sales agent.
---

# Improve the agent (reviewer only)

Adapted from ShowMe's employee-surfaces + the "no stricter side effects" and
"general, not patches" rules. **Only the reviewer runs this.** The team builds
and debugs it; it doesn't apply changes by hand.

## 0. Input
One problem with: cause, evidence (run ids, count), proposed change, metric
that should move. No evidence → stop, don't change anything.

## 1. Classify the change
| Kind | Example | Where |
|---|---|---|
| Rule / behaviour | "ask what they need before offering" | prompt (`update_prompt`) |
| Opening | "say who and why in the first turn" | initial message (`set_initial_message`) |
| Tool use | "always quote before ordering" | tool description (`update_tool`) |

Never change tool names/parameters, the catalog or the 20 public tests.

## 2. Check the prompt first
`get_prompt_editing_context` on the branch. If something already says the rule
(or the opposite), edit that one place instead of adding a second rule.

## 3. Write the change
- One general rule, not a list of "if the buyer says X, say Y".
- Short and in the prompt's own voice.
- Must not make the agent stricter (no new refusals or hoops for buyers that
  bought before).
- One goal per change. Two problems → two branches, tested apart.
- Never invent prices, never trick the simulated buyer.

## 4. Branch, edit, compare on HappyRobot
1. `create_branch` from `development-branch`. Never edit `development-branch`.
2. Apply the change on the branch; `commit_branch`.
3. Run the same public tests as the baseline, same number of runs (2–3 each),
   plus the holdout suite (`run_test_suite`). Read grades with
   `get_adversarial_test_runs` / `view_run`.
4. Count sales the scoring way: `create_order` **and** the Northstar
   "Order only after an explicit yes" `passed`. Also revenue.

## 5. Ship or drop
- More sales on public, holdout not worse, no buyer lost that bought before →
  `create_pull_request`, `merge_pull_request` and `create_deployment` in the
  same step. Last deploy 15:55.
- Otherwise leave the branch. Iterate at most twice, then hand it back as
  "needs a human".
- Either way, add an entry to `CHANGELOG.md` (evidence with run ids, exact
  change, public and holdout before → after, regressions).
- Also write or update the experiment record `experiments/E<nnn>-<slug>.md`
  (format in `experiments/README.md`) and its row in `experiments/index.md`.
