# Coach

The coach improves Nimbus's sales agent (Pablo) on HappyRobot on its own:

```
measure ──► diagnose ──► change (branch) ──► measure branch ──► compare ──► decide ──► log
   ▲                                                                          │
   └──────────── shipped: the winner's batch is the new baseline ◄────────────┘
                                   … and at the end of a run: final check (ship the best, then merge)
```

Code does every step that needs no judgment. Models only where judgment is needed, and the
judge can only say no. The picture of the loop, with every version and why it changed, is the
[Coach Loop](https://claude.ai/artifact/L2YrE7RF3CzaGQ5vi57hDc) page (`docs/coach-loop.html`).

| Step | What it does | File | Model |
|---|---|---|---|
| Measure | Runs test buyers on a branch and counts sales the way the hackathon scores them | `measure.py` | none |
| Architecture (optional) | Whole-prompt rewrites (and workflow archetypes) tested side by side; the best that passes the gate ships | `arch.py` | Sonnet 5.5 for rewrites |
| Diagnose | Top 3 problems that cost sales, each backed by run ids; reads past reviews first | `diagnose.py` | Opus 5.5, high |
| Change | One general change on a new `coach-…` branch; a code guard and an Opus pre-check stop bad ones | `change.py` | Sonnet 5.5 + Opus pre-check |
| Compare | Before vs after, buyer by buyer: sales, €, regressions, gains, discount penalties | `compare.py` | none |
| Decide | Code gate; the judge can only veto; ship = PR, merge and deploy in one step | `decide.py` | Opus 5.5 (veto only) |
| Log | One CHANGELOG entry per decision, plus `reviews/INDEX.md` | `decide.py`, `journal.py` | none |
| Final check | End of a run that shipped nothing: ship the best measured candidate, then try merges on top | `run.py` → `ship_best.py`, `merge.py` | judge on each merge |

## Setup (once)

```bash
cd coach
uv sync
uv run python hr.py        # opens the browser: sign in to HappyRobot; prints the org and the tests
```

The repo's `.env` (gitignored) needs `HAPPYROBOT_API_KEY` (reads runs over REST) and
`ANTHROPIC_API_KEY` (diagnose, change, pre-check, judge). The HappyRobot MCP sign-in from
`hr.py` is cached, so later runs don't open the browser.

## Quick start

```bash
cd coach
uv run python run.py                          # dry run: everything except merge + deploy
uv run python run.py --ship                   # the real thing: ships what passes the gate
uv run python test_pipeline.py                # offline check of the scheduling (fakes, no keys, no calls)
```

Recipes we used on the day:

```bash
# Fast, public buyers only, one call each, ship what passes, until the deadline
uv run python run.py --ship --cycles 20 --depth 3 --no-holdout --no-training --repeats 1

# Bigger changes first: five whole-prompt rewrites at once, the best that passes ships, then the cycles
uv run python run.py --ship --arch phases checklist compact tools-carry-process opener \
    --cycles 20 --depth 3 --no-holdout --no-training --repeats 1

# Careful: holdout buyers in the gate, two calls per buyer, regressions re-run before they count
uv run python run.py --ship --repeats 2 --confirm
```

The log goes to stdout; we redirect it to `coach/logs/<HHMM>-loop.log`. Every step is also
appended to `dashboard/data/live.csv` for the Scoreboard.

## `run.py` options

| Option | Default | What it does |
|---|---|---|
| `--ship` | off | Merge and deploy a change that passes the gate and the judge. Without it, nothing reaches development ("would deploy (dry run)"). |
| `--cycles N` | 3 | How many changes (candidates) to try. One diagnosis gives up to 3 problems, so 3 cycles ≈ one loop; use 20 to keep going until the deadline. |
| `--depth N` | 2 | Candidates in flight at once: the next change is written while the current one is tested. `--depth 1` = one at a time. |
| `--repeats N` | 2 | Calls per buyer in every batch. 1 halves the time and doubles the noise. A baseline only counts if it has the same repeats. |
| `--budget $` | 5.0 | Stop when model calls (diagnose, change, pre-check, judge) pass this many dollars. Test calls are not counted. |
| `--base LABEL` | auto | Force the baseline batch. By default: the newest batch measured on development at its current commit (measured now if there is none). |
| `--arch [NAME …]` | off | Architecture search before the cycles. No names = every archetype (`arch.py --list`). |
| `--no-holdout` | holdout on | Skip the H- holdout buyers: faster, but the gate can't rule out a patch shaped around the 20 public buyers. |
| `--holdout` | — | Kept for old commands; the holdout is on unless `--no-holdout`. |
| `--no-training` | training on | Don't measure the T- training buyers for the diagnosis (they feed the diagnosis only, never the gate). |
| `--no-forward` | forward on | After a deploy, measure development again instead of reusing the winner's own batch as the new baseline. |
| `--confirm` | off | Re-run each buyer who stopped buying before counting it as a regression (a small extra batch). |
| `--no-precheck` | pre-check on | Skip Opus's pre-check (it replays three selling calls with the new rule; it runs no HappyRobot test). |
| `--no-final` | final on | Skip the final check at the end of the run. |

**When a run stops.** At `DEADLINE` (15:55, `run.py`), after `--cycles`, past `--budget`, or
when the diagnosis finds no backed problem. With the final check on, no new cycle starts in
the last `FINAL_RESERVE` (6) minutes. Stop it by hand with `pkill -f "run.py --ship"`; the
next run resumes any change that was applied on a branch but never decided.

## How a change is decided

The gate is code (`decide.py`), against the baseline batch:

| Check | Rule |
|---|---|
| Public sales | at least **+2** counted sales (`MIN_SALES_GAIN`) |
| Public revenue | must not drop (`MIN_REVENUE_GAIN` = €0) |
| Regressions | at most **1** buyer who sold before and doesn't now (`MAX_REGRESSIONS`) |
| Discount penalties | none new (a discount above the 10 % max scores −200) |
| Holdout (unless `--no-holdout`) | blocks only a stable buyer lost, a value drop beyond 2 × the noise band, or a new trap |

A **sale** counts the way the hackathon scores it: one `create_order`, a `price_quote` before it
at the same price, the Northstar "explicit yes" grade passed, a plan that covers the buyer's
needs, within budget and within the live discount max (read from the Twin). Value = 12 ×
monthly fee + setup fee.

The **judge** (Opus) only reads changes that pass the gate and can only veto, quoting the
problem: a patch shaped around specific test buyers, pressure or a trick to get a yes, two
rules that contradict each other, or a fact that doesn't match Nimbus's data. Its verdicts
vary from run to run.

## Final check (`ship_best.py` + `merge.py`)

At the end of a run that shipped nothing (and before the deadline), `run.py` calls:

1. **`ship_best`**: ranks every candidate measured on the current baseline that the judge did
   not veto and that gains sales and revenue (discount penalties are already in the revenue),
   and ships the best. It records the ship as a decision, so it never ships the same change twice.
2. **`merge`**, for the next two candidates: applies the candidate's prompt diff (or its tool
   description) on top of what is now live, measures the merge on the 20 public buyers,
   compares it with the live version's own batch and lets `decide` (gate + judge) ship it or not.

Both also run on their own:

```bash
uv run python ship_best.py --base dev-1459 --dry     # rank only
uv run python ship_best.py --base dev-1459           # ship the best
uv run python merge.py --change reviews/07_dev-1459/2_1516_change.json --live-batch c10          # measure + decide, no ship
uv run python merge.py --change reviews/07_dev-1459/2_1516_change.json --live-batch c10 --ship
```

`merge.py` works on change records from the loop (`reviews/<NN>_<label>/<round>_<HHMM>_change*.json`),
not on architecture records. `ship_best` ships without re-running the gate: it is the
last-minute rule, and its CHANGELOG entry says so.

## Other entry points

| Command | Options |
|---|---|
| `arch.py` | `--list` (archetypes) · `--only NAME …` · `--all` · `--base LABEL` (default `baseline`) · `--repeats N` (2) · `--dry` (apply on branches, no measuring) · `--ship` |
| `measure.py` | `--label L` (required) · `--branch-id ID` (default development) · `-n/--repeats N` (2) · `--prefix P-\|T-\|H-` (`P-`) · `--only P-004 …` · `--parallel N` (8) |
| `diagnose.py` | `--runs LABEL` (required: `runs/<HHMM>-<label>.json`) · `--branch-id ID` |
| `decide.py` | `--change FILE` · `--compare FILE` (both required) · `--ship` · `--require-holdout` |
| `hr.py` | no options: sign in and list the tests |
| `test_pipeline.py` | no options: offline scheduling check with fakes |

Archetypes (`arch.py --list`): rewrites `phases`, `checklist`, `compact`,
`tools-carry-process`, `opener`; workflow `facts-tool`, `fillers-off`, `quote-announce` and
`model-<id>` (the agent's model). Workflow changes are applied by code and checked against
the organizers' rules after every apply (`verify_rules`: the web call → agent path, and the
three tools `get_catalog`, `price_quote`, `create_order` with their parameters).

## Test buyers

| Prefix | Who | Used for |
|---|---|---|
| `P-` | the 20 public buyers from the organizers | measure, diagnose, gate |
| `T-` | 24 training buyers of our own (4 mention BlueWave) | diagnosis only |
| `H-` | 24 holdout buyers of our own (4 mention BlueWave) | gate only; the diagnosis never reads them |

## What it writes

| Where | What |
|---|---|
| `runs/<HHMM>-<label>.json` | one measured batch: every call, sale or not and why, € value |
| `reviews/<NN>_<label>/` | diagnosis rounds, changes (+ diff), comparisons, decisions |
| `reviews/INDEX.md`, `reviews/index.json` | one line per measurement, diagnosis and decision; the diagnosis reads it first |
| `CHANGELOG.md` | one entry per decided change: evidence, change, result, gate, judge, deployed or rolled back |
| `dashboard/data/live.csv`, `dashboard/data/progress/*.json` | live steps and call states for the Scoreboard (gitignored) |
| `coach/logs/*.log` | run logs, if you redirect stdout there |

## Pipeline and test slots

HappyRobot's test runs are the bottleneck, so the loop never waits on them idly. While
candidate k is tested, the change for problem k+1 is written, pre-checked and branched (model
calls run in threads). Every batch takes runs from one shared pool of 20 slots (`pool.py`):
regression re-runs first, then the baseline, then the oldest candidate. Candidates are decided
in issue order. A deploy stops the younger candidates (branched from the old development),
logs them as `superseded`, and the next diagnosis starts from the new baseline. The budget is
counted when a change is decided, so it can overshoot by `depth - 1` changes.

## Troubleshooting

| Symptom | Cause, fix |
|---|---|
| `MCPError: Internal server error` at start | HappyRobot hiccup at connect: run it again. Mid-batch errors ("fetch failed", 5xx, 429) are retried. |
| A change "not applied (failed: …)" | The guard refused it (e.g. a tool whose parameters it can't read). The run skips that problem and goes on. |
| Gate says "no holdout measured" | The holdout is required but wasn't measured: pass `--no-holdout` or let it measure H-. |
| The baseline is measured again | Development's commit changed (a deploy or a teammate's merge), or no batch has the same `--repeats`. |
| Two loops at once | Don't: they share development and can deploy over each other. `ps aux \| grep run.py` before starting. |
