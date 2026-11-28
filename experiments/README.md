# Experiments: how the coach records its tests

Every change the coach tries on the sales agent is an **experiment**: one
hypothesis, one change, on one HappyRobot branch, measured on the 20 public
buyers. Each experiment is one file in this folder, written so that another
agent can continue the work without the chat that produced it.

**Read `index.md` before proposing a change.** It shows what was tried, what
worked, what broke and what is still open.

## Files

| File | What it is |
|---|---|
| `README.md` | This spec. |
| `index.md` | One row per experiment, oldest first. Start here. |
| `E<nnn>-<slug>.md` | One experiment. `nnn` is zero-padded and never reused. |

Related sources. Link to them instead of copying them:
- `CHANGELOG.md`: the coach's decision log, which the judges read.
- `reviews/`: the run analyses that produced each hypothesis (`reviews/<HHMM>-<topic>.md` notes, `reviews/<NN>_<label>/<round>_<HHMM>.md` coach rounds, `reviews/INDEX.md`; naming rules in CLAUDE.md → Git).
- `dashboard/data/batches.csv` and `runs.csv`: measured numbers per batch and
  per run. `python3 dashboard/collect.py` refreshes them.
- The scoreboard, at the link in `dashboard/ARTIFACT_URL`.

## Experiment file format

Markdown with YAML front matter. The front matter is the machine-readable
part. Keep every key, and use `null` when a value is unknown.

```yaml
---
id: E003                        # unique, same as the file name prefix
title: Risk-free close          # 2-5 words
cycle: 3                        # coach cycle number used in CHANGELOG.md
status: candidate               # proposed | running | candidate | deployed | dropped | rolled_back | superseded
date: 2026-11-28
branch: coach/c3-risk-free-close
branch_id: 01a221ba-c7e1-7ed0-acfe-57ce9a536e33
parent: E002                    # experiment the branch was forked from; null for the baseline
commit: 01a221ba-c7e4-7c18-ab24-b433c0066dd1
pr: 3                           # HappyRobot PR number into development-branch, or null
nodes_changed: [Prompt]         # workflow nodes touched
hypothesis: >-                  # one sentence: "If we X, metric Y moves, because Z"
  ...
change: >-                      # the rule that was added, changed or removed, in plain words
  ...
evidence_runs: [7d327ab6, 3357c3fd]   # runs that justified the change (8-character prefixes)
metric: eur_per_buyer           # kept EUR / buyers in the batch
baseline: {ref: E002, eur_per_buyer: [29.81, 28.56]}
result:
  batches:                      # one entry per measured batch of about 20 buyers
    - {commit: 01a221bb-1e72, at: "2026-11-28T10:40Z", buyers: 20, sold: 13, not_sold: 7, eur_per_buyer: 34.16, northstar_fails: 2}
  eur_per_buyer_avg: 32.79
  delta_vs_baseline: 3.60
  side_effects: []              # anything that got worse: northstar fails, discounts, orders from no-need buyers
verdict: kept                   # kept | dropped | inconclusive | regression
next: >-                        # what the next experiment should test
  ...
---
```

Below the front matter, the body has four short sections:

1. `## Hypothesis`: why we expected the change to help. Link the review.
2. `## What was done`: the exact change, and where (node, prompt section).
3. `## Result`: the numbers against the baseline, and which buyers changed outcome.
4. `## Learnings`: what to keep, what to avoid, open questions.

## Rules

- **One experiment = one hypothesis = one branch.** Two ideas go in two files.
- **Numbers come from `dashboard/data/`, never from memory.** That data is
  exact per run.
- **Noise:** two batches of the same agent differ by about ±€1.5 per buyer.
  A smaller delta is `inconclusive` unless it repeats over several batches.
- **Kept EUR:** an order from a buyer who needs nothing counts as 0, because
  they cancel.
- **Orders without an explicit yes** (northstar fails) are a cancel risk.
  Always list them in `side_effects`. A rise in them is a regression even
  when EUR goes up.
- **Status changes** (candidate to deployed, a rollback) edit the existing
  file and add a CHANGELOG entry. They never create a new file.
- **Changes must be general sales rules.** No buyer names, persona text or
  persona numbers in a change: hidden buyers are 35% of the score.
- **No transcripts.** Cite run id prefixes instead.

## How an agent adds an experiment

1. Read `index.md` and the `next` field of the latest experiment.
2. Create `E<next id>-<slug>.md` from the format above, with status `proposed`.
3. Run the change with the `coach-cycle` and `improve-agent` skills: branch,
   edit, commit, then all 20 buyer tests on the branch.
4. Run `python3 dashboard/collect.py`. Fill `result` from
   `dashboard/data/batches.csv`, then set `status` and `verdict`.
5. Update the row in `index.md`, add the CHANGELOG entry and commit.
   Pushing follows the subagent-review rule in CLAUDE.md → Git.
