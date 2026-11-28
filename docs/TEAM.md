# Team guide: working with the coach

The coach is the agent in this repo. It measures the sales agent (Pablo, on
HappyRobot), finds what loses sales, changes the agent on its own branch,
compares the change on the public tests and the holdout suite, and logs
everything. This page covers setup and the daily workflow. The rules live in
`CLAUDE.md`.

## 1. Get the code
```bash
git checkout main && git pull --rebase origin main
```
Everyone commits straight to `main` (no PRs). Never force-push.

## 2. Your API key
Copy `.env.example` to `.env` and fill in your own HappyRobot key. `.env` is
gitignored and must never be committed. Don't paste the key in a chat either.
```
HAPPYROBOT_API_KEY=<your-key>
HAPPYROBOT_BASE_URL=https://platform.eu.happyrobot.ai/api/v2
```
Our org is on the **EU** cluster.

## 3. Claude Code MCP servers
`.mcp.json` already has both servers. Start `claude` in the repo folder, run
`/mcp` and sign in once to each:
- `happyrobot`: the official EU MCP. Use the email your invite went to.
- `happyrobot-docs`: the API and product docs.

## 4. See the results
- **`CHANGELOG.md`:** every deployed or rolled-back change (vN entries),
  measured the scoring way: sales counted and their value.
- **`reviews/INDEX.md`:** one line per measurement, with the coach's diagnoses.
- **`experiments/index.md`:** one structured record per test, with its
  hypothesis, what was done, the result and what's next. The format is in
  `experiments/README.md`.
- **Coach Scoreboard:** the link in `dashboard/ARTIFACT_URL`. It shows every
  branch and batch: buyers sold and not sold, and orders without a clear yes.
  Its EUR is the monthly fee per buyer, an earlier metric; for the scoring
  metric use `CHANGELOG.md`.
  - Refresh it in Claude Code with `/dashboard-refresh`.
  - Refresh the data only with `python3 dashboard/collect.py` (needs `.env`).

## 5. Running the coach
The coach is the Python pipeline in `coach/` (details in `coach/README.md`):
measure → diagnose → change → compare → decide → log, looped by `run.py`.
```bash
cd coach && uv sync
uv run python hr.py                               # first time: sign in to HappyRobot
uv run python run.py                              # dry run: no merge or deploy
uv run python run.py --ship --cycles 3 --budget 5 # ships, stops at 15:55
uv run python arch.py --only phases --repeats 2   # architecture search: test one structure
uv run python run.py --depth 1                    # pipelining off (default --depth 2)
```
`arch.py` compares whole structures of Pablo: prompt rewrites (phases,
checklist, compact rules, tools that carry the process, opener) and workflow
changes (the agent's model, a read-only company-facts tool, agent settings).
Code checks the main path and the three tools after every change. See
`coach/README.md`.
The loop is pipelined: the next change is prepared while the current one is
tested, and all test runs share one pool of 8 slots (`coach/pool.py`).
It needs `HAPPYROBOT_API_KEY` and `ANTHROPIC_API_KEY` in `.env`. Only one
person runs `--ship` at a time. `coach/loop.sh` is the first coach (legacy).
It refuses to run unless `COACH_LEGACY=1`, and never alongside `run.py --ship`.
- One cycle is: measure, read, diagnose, change one thing on a branch, compare
  on public **and** holdout, then deploy or leave the branch, and log it.
- Before trying anything, read `reviews/INDEX.md` and `experiments/index.md`.
  Every test also gets an `experiments/E<nnn>-*.md` record.

## 6. Rules (from CLAUDE.md)
- **Never hand-edit the sales agent** on HappyRobot. Only coach changes count
  for the judges.
- **No push without a subagent review.** Before every push, Claude runs three
  reviewers in parallel: correctness, secrets & privacy, hackathon rules. The
  `push` skill does it (pull with rebase, review, push).
- **A sale** is a `create_order` *and* a pass on the Northstar "Order only
  after an explicit yes". Orders without a clear yes don't count.
- **Changes are general sales rules,** never tricks for one buyer. Hidden
  buyers decide 35% of the score, and the holdout suite guards against
  overfitting.
- **Deadlines:** last merge and deploy by 15:55; freeze at 16:00 on
  `development-branch`.
- Everything in the repo is in English.

## 7. Open items from the first coach (experiments E001-E004)
- HappyRobot PR #1 (E001: needs, facts and close) has no explicit-yes
  failures.
- PRs #2 and #3 (E002, E003) earn more, but some of their orders come without a
  clear yes, so those orders don't count as sales. E004 is the proposed fix.
- These PRs predate the Python coach. Measure them with `coach/measure.py`
  before deciding anything.
