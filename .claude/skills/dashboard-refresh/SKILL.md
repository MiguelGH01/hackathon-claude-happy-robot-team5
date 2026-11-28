---
name: dashboard-refresh
description: Refresh the team's Coach Scoreboard - run dashboard/collect.py to pull buyer runs from every HappyRobot branch, upload the CSVs to the shared claude.ai dashboard and commit the data. Use on "/dashboard-refresh", "update the dashboard", "refresh the scoreboard", or at the end of a coach cycle.
---

# Refresh the Coach Scoreboard

1. `python3 dashboard/collect.py` (needs `HAPPYROBOT_API_KEY` in `.env`).
   It prints one line per batch; check the numbers look sane.
2. Upload the three files to the dashboard in `dashboard/ARTIFACT_URL` with the
   Artifact tool (`url`, `asset: true`, one `file_path` per call because they
   are CSV): `dashboard/data/batches.csv`, `runs.csv`, `events.csv`.
3. Point the datasets at the new uploads with `ArtifactData` `update` on
   `datasets/batches`, `datasets/runs`, `datasets/events`:
   `source.url` = the new `/_blob/<id>`, `updated: {at: <now ISO>, by: "coach collector"}`.
4. If `dashboard/page/index.html` changed, write it to `files/index.html`
   (read the stored one first: people may have edited words with the pencil).
5. Read `data/users/me/check` and `runs` once; fix what they report.
6. Commit `dashboard/data/` (and the page if changed). Pushing follows the
   subagent-review rule in CLAUDE.md → Git.

The dashboard is a claude.ai Artifact: teammates open the link once it is
shared from its Share menu; editors can refresh it too.

## Runs now (the loop scoreboard, `dashboard/LOOP_ARTIFACT_URL`)

Its first tab shows one card per branch measured in the last 3 hours (latest
public P- and training T- batch, and both together: calls finished, sold, %,
€, € per call, one square per call) and everyone's test calls on HappyRobot in
the last 30 minutes. `coach/measure.py` writes each batch's live state to
`dashboard/data/progress/` (gitignored) as calls move; only batches measured
on this machine get a card.

1. `python3 dashboard/live.py` → `dashboard/data/progress.csv`, `platform.csv`
   (`live.csv` is written by `coach/run.py`).
2. Upload `progress.csv`, `platform.csv` and `live.csv` to the loop scoreboard
   (Artifact tool, `url` from `dashboard/LOOP_ARTIFACT_URL`, `asset: true`, one
   call each).
3. One `ArtifactData` `batch` of `update`s on `datasets/progress`,
   `datasets/platform`, `datasets/live`: `source.url` = the new `/_blob/<id>`,
   `updated: {at: <now UTC ISO>, by: "dashboard/live.py"}`, each pinned with
   `if_version` (read the datasets once to get the versions).

While batches run, repeat every 3 minutes (`/loop 3m` or a cron in Claude Code).
