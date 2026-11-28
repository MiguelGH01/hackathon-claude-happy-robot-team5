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
Use whichever tool set the workspace supports. Check once per session:
- **Branches** (Prisma MCP `happyrobot-prisma`): fork `development-branch` into
  `coach/<yyyymmdd-hhmm>-<slug>`, edit the working tree, commit with the
  problem + evidence in the message. Deploy = merge into `development-branch`
  and deploy its head to the development target.
- **Versions** (`happyrobot` MCP): `manage_versions` fork the version live in
  development, then `update_workflow_nodes` on the fork. Deploy =
  `manage_versions` publish with `environment=development`, passing
  `unpublish_version_id` for the previous one.

Then:
1. Edit only the mapped nodes. Never touch what's live in place.
2. `fix_broken_vars` / `get_available_variables` if a variable was touched.
3. Add an eval that would have caught the problem (from the evidence runs:
   `derive_prompt_test_from_run` or `derive_adversarial_test` when possible), plus an adversarial test if it's a rule
   buyers could push against.
4. Test the fork: the new eval must pass **and** existing evals/northstars must
   still pass. Then run the public buyer suite (e2e scenarios / test suite)
   against the fork and compute EUR per buyer with the `analyze-runs` formula.

## 5. Anti-overfit check (hidden buyers are 35% of the score)
Reject your own change if it names a specific buyer, person, scenario, or
script line, or if its EUR gain comes from a single buyer run. Rewrite it
as the general sales rule behind it, or drop it.

## 6. Decide (automatic, no human)
- Deploy only if: new eval passes, no existing eval regresses, and
  **EUR per buyer on the fork > EUR per buyer of the deployed one** on the
  same buyer set.
- Otherwise drop the fork; iterate at most twice on the same problem, then
  log it as "dropped" and move to the next problem.
- Every decision (deployed / dropped) is appended to `CHANGELOG.md` (format in
  the `coach-cycle` skill), with run ids and EUR before → after.
- Every change has an experiment record `experiments/E<nnn>-<slug>.md`
  (`experiments/README.md`): create it as `proposed` before forking, fill
  `result`, `status` and `verdict` after the buyer tests. Count northstar
  fails on **every** run of the batch (`dashboard/data/batches.csv`), not a
  sample: a rise is a regression even when EUR goes up.

## 7. Close the loop
Next cycle re-measures the deployed version on fresh buyer runs. EUR below
the previous deployed score → **roll back automatically** (redeploy the
previous version/commit) and log `rolled back` with the evidence.
