#!/usr/bin/env python3
"""Build the Scoreboard's "Runs now" data. No model.

Writes:
  dashboard/data/progress.csv  one row per test run of every batch measured in the last 3 hours
                               (dashboard/data/progress/*.json, written live by coach/measure.py; batches
                               saved in runs/*.json in the last 90 minutes are added as done):
                               batch, branch, version (commit), suite, batch state, run state, € of the run
  dashboard/data/platform.csv  one row per branch with test runs started on HappyRobot in the last
                               30 minutes (REST API): running and finished, whoever started them

Usage: python3 dashboard/live.py
"""
import csv
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dashboard" / "data"
PROGRESS = DATA / "progress"
sys.path.insert(0, str(ROOT / "dashboard"))
import collect  # noqa: E402

LOCAL = timedelta(hours=1)  # Madrid
SUITES = {"P-": "public", "H-": "holdout", "T-": "training"}


def _alive(pid) -> bool:
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, TypeError, ValueError):
        return False


def finished_rows(skip: set[str], names: dict[str, str]) -> list[dict]:
    """Batches measured before live progress existed (runs/*.json of the last 90 minutes), as done."""
    since = datetime.now() - timedelta(minutes=90)
    out = []
    for f in sorted((ROOT / "runs").glob("*.json")):
        try:
            d = json.loads(f.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if d.get("label") in skip or not d.get("at") or datetime.fromisoformat(d["at"]) < since:
            continue
        rows = d.get("rows") or []
        if len({r["test"][:2] for r in rows}) > 1:
            continue  # a merged baseline (P- and T- of other batches): its batches are shown on their own
        commit = next((r.get("commit_id") for r in rows if r.get("commit_id")), "") or ""
        prefix = (rows[0]["test"][:2] if rows else "")
        for r in rows:
            out.append({
                "batch": d["label"], "branch": names.get(d.get("branch_id"), (d.get("branch_id") or "")[:8]),
                "version": commit[-8:], "suite": SUITES.get(prefix, prefix), "batch_state": "done",
                "started": "", "updated": d["at"][11:19], "test": r["test"], "rep": r["rep"],
                "state": "sold" if r.get("sale") else "error" if r.get("error") else "not sold",
                "revenue": r.get("revenue", 0.0),
            })
    return out


def progress_rows() -> list[dict]:
    since = datetime.now() - timedelta(hours=3)
    out = []
    for f in sorted(PROGRESS.glob("*.json")):
        try:
            d = json.loads(f.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if datetime.fromisoformat(d["updated"]) < since:
            continue
        open_runs = any(r["state"] in ("queued", "running", "grading") for r in d["rows"].values())
        state = "done" if d.get("finished") or not open_runs else "running" if _alive(d.get("pid")) else "stopped"
        for r in d["rows"].values():
            out.append({
                "batch": d["batch"], "branch": d["branch"], "version": (d.get("commit") or "")[-8:],
                "suite": SUITES.get(d["prefix"], d["prefix"]), "batch_state": state,
                "started": d["started"][11:16], "updated": d["updated"][11:19],
                "test": r["test"], "rep": r["rep"],
                "state": r["state"] if state != "stopped" or r["state"] in ("sold", "not sold", "error") else "stopped",
                "revenue": r.get("revenue", 0.0),
            })
    return out


def platform_rows(api, branches: list[dict]) -> list[dict]:
    """Test runs started in the last 30 minutes, by branch (commit → branch via each branch's head)."""
    since = datetime.now(timezone.utc) - timedelta(minutes=30)
    runs, page = [], 1
    while page <= 5:
        p = api.get("/runs/", use_case_id=collect.WORKFLOW_ID, page=page, page_size=100, sort="desc")
        batch = collect.items(p, "data")
        fresh = [r for r in batch if collect.ts(r["timestamp"]) >= since]
        runs += fresh
        if len(fresh) < len(batch) or not batch:
            break
        page += 1
    by_commit: dict[str, str] = {}
    for b in sorted(branches, key=lambda b: b["name"] != collect.DEV_BRANCH_NAME):  # development wins a shared head
        for c in (b.get("head_commit"), b.get("working_commit")):  # tests on a branch run its working commit
            if c:
                by_commit.setdefault(c, b["name"])
    groups: dict[tuple, dict] = {}
    for r in runs:
        if not r.get("is_e2e_test"):
            continue
        c = r.get("commit_id") or ""
        key = (by_commit.get(c, "older version"), c[-8:])
        g = groups.setdefault(key, {"branch": key[0], "version": key[1], "running": 0, "finished": 0, "first": None, "last": None})
        g["running" if r.get("status") in ("running", "queued", "pending") else "finished"] += 1
        t = (collect.ts(r["timestamp"]) + LOCAL).strftime("%H:%M")
        g["first"] = min(g["first"] or t, t)
        g["last"] = max(g["last"] or t, t)
    return sorted(groups.values(), key=lambda g: (-g["running"], g["branch"]))


def write(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    api, branches, plat = None, [], []
    try:
        api = collect.Api(*collect.load_env())
        branches = collect.items(api.get(f"/workflows/{collect.WORKFLOW_ID}/branches"), "items")
        plat = platform_rows(api, branches)
    except SystemExit as e:  # API down or no key: keep the progress part
        print(f"platform runs skipped: {e}")
    prog = progress_rows()
    prog += finished_rows({r["batch"] for r in prog}, {b["id"]: b["name"] for b in branches})
    write(DATA / "progress.csv", prog, ["batch", "branch", "version", "suite", "batch_state", "started", "updated",
                                        "test", "rep", "state", "revenue"])
    write(DATA / "platform.csv", plat, ["branch", "version", "running", "finished", "first", "last"])
    batches = {}
    for r in prog:
        b = batches.setdefault(r["batch"], [r["batch_state"], 0, 0, 0])
        b[1] += 1
        b[2] += r["state"] in ("sold", "not sold", "error")
        b[3] += r["state"] == "sold"
    for k, (st, n, done, sold) in batches.items():
        print(f"{k}: {st} · {done}/{n} done · {sold} sold")
    for g in plat:
        print(f"HappyRobot · {g['branch']} ({g['version']}): {g['running']} running, {g['finished']} finished since 30 min")


if __name__ == "__main__":
    main()
