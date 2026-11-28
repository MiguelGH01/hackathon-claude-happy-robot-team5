---
name: demo-recap
description: Build the before/after story of what the reviewer changed in the HappyRobot sales agent - each improvement cycle with the problem found, the evidence, the change, the test result and the metric before vs after - for the hackathon pitch or a status check. Use on "/demo-recap", "what has the reviewer done?", "prepare the demo", "recap".
---

# Demo recap

Adapted from ShowMe's recap. Same shape every time, plain language, short.

## Sources
- `CHANGELOG.md` (each `improve-agent` change) and `reviews/*.md` (each
  `analyze-runs` output).
- `get_adversarial_test_runs` / `view_run` for current numbers.
- `experiments/index.md` (one record per test: hypothesis, change, result) and
  the Coach Scoreboard (`dashboard/ARTIFACT_URL`, data in `dashboard/data/`).
- `git log` for what was built in the reviewer itself.

## Output
```
Sales agent: <workflow> · deployed commit <c> (<n> changes by the coach)
Sales: public <before> → <now> · holdout <before> → <now> · revenue €<before> → €<now>

Cycle 1 · <date>
  Found:   <problem> (<n> runs, ids)
  Changed: <one line, node>
  Tested:  <evals passed / failed>
  Result:  <metric before → after> | rolled back because …
Cycle 2 · …

Reviewer itself: <what we built today, 3 bullets max>
Not done / not proven: <honest list>
```
Never claim an improvement the runs don't show; "not enough runs yet" is a
valid result.
