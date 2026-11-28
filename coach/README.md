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
| 0 Architecture (optional): prompt structures, model, facts tool, agent settings vs each other; organizer rules checked in code | `arch.py` | Sonnet 5.5, medium for rewrites; code for workflow changes (+ gate, judge) |
| Loop, pipelined: next change prepared while the current one is tested; one shared pool of 20 test slots; in-order decisions; a deploy flushes younger candidates | `run.py`, `pool.py` | — |

## Run

```bash
cd coach
uv sync
uv run python hr.py                 # first time: sign in to HappyRobot in the browser
uv run python run.py                # dry run: no merge/deploy
uv run python run.py --ship --cycles 3 --budget 5
uv run python run.py --ship                 # holdout H- buyers are measured and gate by default (--no-holdout skips)
uv run python arch.py --list                      # architecture archetypes
uv run python arch.py --only phases --repeats 2   # test one, no shipping
uv run python run.py --arch --cycles 2            # architecture round, then the usual cycles
uv run python run.py --depth 1                    # no pipelining (one candidate at a time)
uv run python test_pipeline.py                    # offline check of the scheduling (fakes, no keys)
```

Needs `HAPPYROBOT_API_KEY` and `ANTHROPIC_API_KEY` in the repo's `.env`.
Stops at 15:55, after `--cycles`, or past `--budget` dollars. Resumes the
changes that were applied but never decided (made from the current baseline).

**Pipeline (`--depth`, default 2).** HappyRobot's test runs are the bottleneck,
so the loop never waits on them idly: while candidate k is tested, the change
for problem k+1 is written, pre-checked and branched (model calls run in
threads). Every batch takes runs from one pool of 20 slots (`pool.py`; regression
re-runs and the oldest candidate first). Candidates are decided in issue order.
A deploy stops the younger candidates (branched from the old development), logs
them as `superseded` in the index, and the next diagnosis starts from the new
baseline. By default the winner's own batch is that baseline when development
has exactly its prompt, tools and greeting; `--no-forward` measures development
again instead. A regressed buyer counts from the batch itself; `--confirm` re-runs it first. A deploy wastes at most the younger candidates' work; the budget
check counts a change's cost when it is decided, so it can overshoot by
`depth - 1` changes. `arch.py` proposes and tests all archetypes at once
through the same pool.
