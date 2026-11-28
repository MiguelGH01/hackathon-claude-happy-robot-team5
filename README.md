# Self-improving sales agent — team 5

Claude Community × HappyRobot hackathon (Nov 28). Nimbus Telecom's sales agent (Pablo) runs on
HappyRobot. This repo is the **coach**: a Claude loop that measures Pablo on test buyers, reads
the lost sales, changes one thing on a branch, measures again and ships only what sells more.

```
measure ──► diagnose ──► change (branch) ──► measure branch ──► compare ──► decide ──► log
   ▲                                                                          │
   └──────────── shipped: the winner's batch is the new baseline ◄────────────┘
```

**Full guide: [coach/README.md](coach/README.md)** (every option, the gate, the final check,
outputs, troubleshooting). Loop picture with every version: [Coach Loop](https://claude.ai/artifact/L2YrE7RF3CzaGQ5vi57hDc).

## Run the coach

```bash
cp -n .env.example .env     # if you have none; fill HAPPYROBOT_API_KEY and ANTHROPIC_API_KEY
cd coach
uv sync
uv run python hr.py         # once: sign in to HappyRobot in the browser
```

```bash
uv run python run.py                 # dry run: everything except merge + deploy
uv run python run.py --ship          # real run: ships what passes the gate and the judge
```

Fast run until the deadline (public buyers only, one call each; skips the holdout anti-overfitting check):

```bash
uv run python run.py --ship --cycles 20 --depth 3 --no-holdout --no-training --repeats 1
```

| Option | Default | What |
|---|---|---|
| `--ship` | off | Merge + deploy what passes; without it nothing reaches development |
| `--cycles N` | 3 | Changes to try |
| `--depth N` | 2 | Candidates in flight at once |
| `--repeats N` | 2 | Calls per buyer per batch |
| `--budget $` | 5.0 | Stop after this much model spend |
| `--arch [NAME …]` | off | Try whole-prompt rewrites first |
| `--no-holdout` / `--no-training` | on | Skip our own holdout / training buyers |
| `--confirm` | off | Re-run lost buyers before counting a regression |
| `--no-final` | on | Skip the end-of-run final check (ship best, then merge) |

One loop at a time (`ps aux | grep run.py` first). Stop with `pkill -f run.py`.

## Where things are

| Path | What |
|---|---|
| `coach/` | the loop (`run.py` is the entry point) |
| `CHANGELOG.md` | every decision: evidence, change, result, deployed or rolled back |
| `runs/`, `reviews/` | measured batches, diagnoses, comparisons (`reviews/INDEX.md`) |
| `experiments/` | one file per experiment (`experiments/index.md`) |
| `holdout/` | our own training and holdout buyers |
| `dashboard/` | Coach Scoreboard data |
| `docs/TEAM.md` | team setup and workflow |
| `CLAUDE.md` | rules for Claude Code in this repo |
