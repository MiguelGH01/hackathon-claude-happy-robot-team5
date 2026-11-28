---
name: demo-recap
description: Build the before/after story of what the reviewer changed in the HappyRobot sales agent - each improvement cycle with the problem found, the evidence, the change, the test result and the metric before vs after - for the hackathon pitch or a status check. Use on "/demo-recap", "what has the reviewer done?", "prepare the demo", "recap".
---

# Demo recap

Adapted from ShowMe's recap. Same shape every time, plain language, short.

## Sources
- `CHANGELOG.md` (every coach decision, with evidence and EUR), `reviews/*.md` (each `analyze-runs` output) and `coach/state.json`
  (what is deployed now).
- `monitor_runs` / `get_workflow_details` for current version and numbers.
- `git log` for what was built in the reviewer itself.

## Output
```
Sales agent: <workflow> · now on version <v> (<n> versions by the reviewer)
EUR per buyer: <starting agent> → <now> (<runs before> vs <runs after>)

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
