# Coach

Improves the Nimbus sales agent on HappyRobot on its own. Code does every step
that needs no judgment; models only where judgment is needed.

| Step | File | Model |
|---|---|---|
| 1 Measure: run tests on a branch, count sales the scoring way | `measure.py` | none |
| 2 Diagnose: top 3 problems backed by run ids, reads past reviews | `diagnose.py` | Opus 5.5, high |
| 3 Change: one change on a new coach branch, guarded by code | `change.py` | Sonnet 5.5, medium |
| 4 Compare: test by test, public + holdout | `compare.py` | none |
| 5 Decide: code gate; judge can only veto; ship = PR, merge, deploy | `decide.py` | Opus 5.5, high (veto only) |
| 6 Log: CHANGELOG entry + reviews index | `decide.py`, `journal.py` | none |
| Loop | `run.py` | — |

## Run

```bash
cd coach
uv sync
uv run python hr.py                 # first time: sign in to HappyRobot in the browser
uv run python run.py                # dry run: no merge/deploy
uv run python run.py --ship --cycles 3 --budget 5
uv run python run.py --ship --holdout       # also measure the H- holdout buyers and require them
```

Needs `HAPPYROBOT_API_KEY` and `ANTHROPIC_API_KEY` in the repo's `.env`.
Stops at 15:55, after `--cycles`, or past `--budget` dollars. Resumes a change
that was applied but never decided.
