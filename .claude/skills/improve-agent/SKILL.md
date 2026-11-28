---
name: improve-agent
description: The reviewer's playbook for changing the HappyRobot sales agent - takes a problem backed by runs (from analyze-runs or triage-run), maps the change to every node it must reach, forks a version, edits the fork, tests it on HappyRobot (node tests, custom evals, adversarial tests), and publishes only if it passes and blocks nothing that worked before. Use only inside the reviewer agent; Claude Code and the team never run it by hand against the sales agent.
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
| Knowledge / rule | "never quote a price before qualifying" | prompt node(s) |
| Flow | "ask budget before booking" | prompt + condition nodes |
| Tool | booking tool fails on time zones | tool node config / variables |
| Eval | the agent passed but shouldn't have | northstars / custom evals |

## 2. Map it to every node before editing
The sales agent is one brain in several nodes (e.g. opener, qualification,
objection handling, booking, voicemail, follow-up). List each node the rule
must reach and say "same change", "different wording" or "not needed + why".
A rule fixed in one node and contradicted in another is worse than none.
Before adding, search the existing prompts: if something already says it (or
the opposite), edit that one place instead of adding a second rule.

## 3. Write the change
- One general rule, not a list of "if lead says X, say Y".
- Short and in the prompt's own voice and language.
- Must not make the agent stricter than asked (no new refusals, no extra hoops
  for leads that converted before).
- One goal per change. Two problems → two changes, tested apart.

## 4. Fork, edit, test on HappyRobot
1. `manage_versions` → fork the live version. Never edit the live one.
2. `update_workflow_nodes` on the fork, only the mapped nodes.
3. `fix_broken_vars` / `get_available_variables` if a variable was touched.
4. Add an eval that would have caught the problem (`manage_custom_evals`, from
   the evidence runs), plus `manage_adversarial_tests` if it's a rule leads
   could push against.
5. `test_workflow` on the fork: the new eval must pass **and** the existing
   evals/northstars must still pass (nothing that worked breaks).

## 5. Publish or drop
- All green → `manage_versions` publish; record version, change, evidence and
  expected metric in `reviews/changes.md`.
- Anything red → don't publish; record why. Iterate at most twice, then hand
  it back as "needs a human".

## 6. Close the loop
Next `analyze-runs` compares the new version's runs with the old one on the
expected metric. Didn't move or got worse → roll back (publish the previous
version) and record it.
