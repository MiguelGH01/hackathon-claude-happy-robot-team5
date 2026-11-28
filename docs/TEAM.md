# Team guide: working with the coach

The coach is the agent in this repo. It reads the runs of the sales agent
(Pablo, on HappyRobot), finds what loses money, changes the agent on its own
branch, tests the change on the 20 public buyers, and logs everything. This
page covers setup and the daily workflow.

## 1. Get the code
```bash
git fetch origin
git checkout feat/coach-loop      # switch to main once the PR is merged
```

## 2. Your API key
Copy `.env.example` to `.env` and fill in your own HappyRobot key. `.env` is
gitignored and must never be committed. Don't paste the key in a chat either.
```
HAPPYROBOT_API_KEY=<your-key>
HAPPYROBOT_BASE_URL=https://platform.eu.happyrobot.ai/api/v2
```
Our org is on the **EU** cluster.

## 3. Claude Code MCP servers
Run these **inside the repo folder**. Local scope belongs to that folder.
```bash
# workflow tools (reads runs, versions)
claude mcp add -s local happyrobot -e HAPPYROBOT_CLUSTER=eu \
  -e HAPPYROBOT_API_KEY="$(grep '^HAPPYROBOT_API_KEY=' .env | cut -d= -f2-)" \
  -- npx -y @happyrobot-ai/mcp
# branches, commits, PRs, buyer tests, Twin SQL (needed for coach cycles)
claude mcp add --transport http happyrobot-prisma https://mcp.platform.eu.happyrobot.ai/prisma/mcp
```
Then start `claude`, run `/mcp`, and authenticate `happyrobot-prisma` and
`happyrobot-docs`. The docs server is already in `.mcp.json`.

## 4. See the results
- **Scoreboard:** the link in `dashboard/ARTIFACT_URL`. It shows EUR per
  buyer for every branch and batch, buyers sold and not sold, orders without a
  clear yes, and the coach's decisions.
- **Refresh it:** in Claude Code run `/dashboard-refresh`. To refresh the data
  only, run `python3 dashboard/collect.py`.
- **Experiments:** `experiments/index.md`. There is one file per test, with
  its hypothesis, what was done, the result and what's next.
- **Decision log:** `CHANGELOG.md`.

## 5. Running a test
- Ask Claude Code to "run a coach cycle" (the `/coach-cycle` skill), or run
  `coach/loop.sh --once`.
- Each test is one experiment: one hypothesis, one change, one branch
  `coach/c<n>-<slug>`, measured on all 20 buyers. The result goes into
  `experiments/E<nnn>-*.md`, `CHANGELOG.md` and the scoreboard.
- Read `experiments/index.md` first, and pick up the latest `next`.

## 6. Rules (from CLAUDE.md)
- **Never hand-edit the sales agent** on HappyRobot. Only coach changes count
  for the judges.
- **No push without a subagent review.** Claude runs three reviewers
  (correctness, secrets & privacy, hackathon rules) before every push. The
  `open-pr` skill does it for you.
- **Deploying to development** means merging the coach's PR on HappyRobot,
  and a person has to approve it: the coach can't approve its own PR.
- **Changes are general sales rules,** never tricks for one buyer. 30 hidden
  buyers decide 35% of the score.
- Everything in the repo is in English.

## 7. Where we are (2026-11-28, about 11:15)
| Experiment | EUR / buyer | Orders without a clear yes | State |
|---|---|---|---|
| E000 starting agent (live) | 26.74 | 0 | deployed |
| E001 needs, facts and close | 28.00 avg | 0 | PR #1, safe to merge |
| E002 fitting offer, price ladder | 29.19 avg | 5 | PR #2, regression |
| E003 risk-free close | 32.79 avg | 3 | PR #3, regression |
| E004 explicit-yes close | – | – | proposed: fix the regression and keep E003's EUR |

Freeze: 16:00. Only what is deployed on **development** at that time counts.
