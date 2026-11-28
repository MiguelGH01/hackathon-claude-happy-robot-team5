#!/usr/bin/env python3
"""Collect coach results from every HappyRobot branch into dashboard/data/.

Reads HAPPYROBOT_API_KEY (and optional HAPPYROBOT_BASE_URL) from the
environment or the repo's .env. Writes:
  dashboard/data/results.json  everything (branches, batches, runs, events)
  dashboard/data/batches.csv   one row per buyer batch
  dashboard/data/runs.csv      one row per buyer run
  dashboard/data/events.csv    coach decisions parsed from CHANGELOG.md
  dashboard/data/cycles.csv    one row per coach-loop decision (reviews/*/_decision.json)
Run outputs are cached in dashboard/.cache/ (gitignored); only summaries are
written to data/, never full transcripts.

Usage: python3 dashboard/collect.py
"""
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dashboard" / "data"
CACHE = ROOT / "dashboard" / ".cache"

WORKFLOW_ID = "01a21e9b-6fc9-76bc-be17-821d640073b0"
AGENT_NODE = "01a21e9b-6ff3-7995-b6d1-e845a231f315"
DEV_BRANCH_NAME = "development-branch"
BATCH_GAP_S = 180  # runs of one branch/commit started within 3 min = one batch
NO_NEED_MARK = "You don't need anything from Nimbus"
# Development runs before this moment are setup noise (org setup tests), not
# buyer batches; leave them out. Override with DASHBOARD_DEV_SINCE (ISO UTC).
DEV_SINCE = "2026-11-28T09:00:00+00:00"


# The repo is English-only; some Northstar grader reasons come back in Spanish.
# The page doesn't show reasons, so a non-English one is replaced by a marker
# (the original stays in the run's HappyRobot grading).
SPANISH = re.compile(r"[áéíóúñ¿¡]|\b(el|la|los|las|que|cliente|pedido|precio|aunque)\b", re.I)


def english(text):
    if len(SPANISH.findall(text)) >= 2:
        return "[grader reason in Spanish; see this run's Northstar grading in HappyRobot]"
    return text


def load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    key = os.environ.get("HAPPYROBOT_API_KEY")
    if not key:
        sys.exit("HAPPYROBOT_API_KEY is not set. Add it to .env in the repo root (see .env.example).")
    base = os.environ.get("HAPPYROBOT_BASE_URL", "https://platform.eu.happyrobot.ai/api/v2").rstrip("/")
    return key, base


class Api:
    def __init__(self, key, base):
        self.key, self.base = key, base

    def get(self, path, **params):
        q = {k: v for k, v in params.items() if v is not None}
        url = f"{self.base}{path}" + (f"?{urllib.parse.urlencode(q)}" if q else "")
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {self.key}", "Accept": "application/json"})
        for attempt in range(6):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    return json.loads(r.read().decode())
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="replace")[:300]
                if e.code in (429, 500, 502, 503, 504) and attempt < 5:
                    time.sleep(min(60, 2 ** attempt * 3))  # rate limit / transient: back off
                    continue
                raise SystemExit(f"GET {path} failed: HTTP {e.code} {body}") from None


def items(payload, *keys):
    """Return the list inside a payload whatever wrapper key the API used."""
    if isinstance(payload, list):
        return payload
    for k in keys + ("items", "data", "runs", "scenarios"):
        v = payload.get(k) if isinstance(payload, dict) else None
        if isinstance(v, list):
            return v
        if isinstance(v, dict):
            inner = items(v, *keys)
            if inner:
                return inner
    return []


def ts(s):
    if not s:
        return None
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def num(x):
    try:
        return round(float(x), 2)
    except (TypeError, ValueError):
        return None


def list_runs(api):
    runs, page = [], 1
    while True:
        p = api.get("/runs/", use_case_id=WORKFLOW_ID, page=page, page_size=100, sort="asc")
        batch = items(p, "data")
        runs += batch
        pg = p.get("pagination", {}) if isinstance(p, dict) else {}
        total = pg.get("total_pages") or pg.get("totalPages")
        more = pg.get("has_next_page") or pg.get("hasNextPage")
        if not batch or (total and page >= total) or (not total and not more and len(batch) < 100):
            break
        page += 1
        if page > 200:  # safety stop
            break
    return runs


def scenario_runs(api, branches):
    """Map target_run_id -> {buyer, branch_name, commit_id, grade, no_need}."""
    dev = next((b for b in branches if b["name"] == DEV_BRANCH_NAME), None)
    if not dev:
        return {}
    scenarios = items(api.get(f"/branches/{dev['id']}/e2e-scenarios"), "scenarios")
    out = {}
    for b in branches:
        if not b.get("head_commit"):
            continue
        for sc in scenarios:
            pid = sc.get("persistent_id") or sc.get("id")
            name = sc.get("name") or pid
            try:
                rs = items(api.get(f"/branches/{b['id']}/e2e-scenarios/{pid}/runs", limit=100), "runs")
            except SystemExit:
                continue  # scenario not present on this branch
            for r in rs:
                rid = r.get("target_run_id")
                if not rid or rid in out:
                    continue
                remarks = r.get("audit_remarks") or []
                fails = [x for x in remarks if x.get("grade") == "failed"]
                failed = bool(fails)
                prompt = (r.get("adversarial_input_snapshot") or {}).get("prompt") or ""
                out[rid] = {
                    "buyer": name.split(" ")[0],
                    "buyer_label": name,
                    "branch": r.get("branch_name") or b["name"],
                    "commit_id": r.get("commit_id"),
                    "result_state": r.get("result_state"),
                    "northstar_failed": failed,
                    "northstar_reason": english((fails[0].get("correction_reason") or "")[:240]) if fails else "",
                    "no_need": NO_NEED_MARK in prompt,
                }
    return out


def agent_summary(api, run_id):
    """Order and quote from the agent transcript; cached once complete."""
    CACHE.mkdir(parents=True, exist_ok=True)
    cached = CACHE / f"{run_id}.json"
    if cached.exists():
        return json.loads(cached.read_text())
    nodes = items(api.get(f"/runs/{run_id}/nodes", node_persistent_id=AGENT_NODE), "data")
    summary = {"order": None, "quote_eur": None, "turns": 0, "close_reason": None}
    if nodes:
        out = api.get(f"/runs/{run_id}/outputs/{nodes[-1]['output_id']}").get("data") or {}
        d = out.get("data") or {}
        entries = d.get("transcript_entries")
        if entries is None:
            try:
                entries = json.loads(d.get("transcript") or "[]")
            except json.JSONDecodeError:
                entries = []
        summary["close_reason"] = d.get("close_reason")
        summary["turns"] = sum(1 for e in entries if e.get("role") == "user")
        for e in entries:
            for call in e.get("tool_calls") or []:
                fn = call.get("function") or {}
                raw = fn.get("arguments")
                if isinstance(raw, dict):
                    args = raw
                else:
                    try:
                        args = json.loads(raw or "{}")
                    except (json.JSONDecodeError, TypeError):
                        args = call.get("args") or {}
                if fn.get("name") == "create_order":
                    summary["order"] = {
                        "plan_id": args.get("plan_id"),
                        "extra_ids": args.get("extra_ids") or "",
                        "discount_pct": num(args.get("discount_pct")) or 0,
                        "eur": num(args.get("final_monthly_fee")),
                    }
            if e.get("role") == "tool" and e.get("name") == "price_quote":
                m = re.search(r'final_monthly_fee\\?"\s*:\s*([0-9.]+)', e.get("content") or "")
                if m:
                    summary["quote_eur"] = num(m.group(1))
    if nodes:
        cached.write_text(json.dumps(summary))
    return summary


def loop_labels():
    """run_id -> label of the coach loop's measured batch (runs/<HHMM>-<label>.json)."""
    out = {}
    for path in sorted((ROOT / "runs").glob("[0-9][0-9][0-9][0-9]-*.json")):
        try:
            d = json.loads(path.read_text())
        except ValueError:
            continue
        for r in d.get("rows", []) if isinstance(d, dict) else []:
            if r.get("run_id"):
                out[r["run_id"]] = d.get("label") or path.stem.split("-", 1)[1]
    return out


def loop_cycles():
    """One row per decision of the coach loop: problem, change, numbers before/after, outcome.

    Built from the loop's own files (reviews/<NN>_<label>/*_decision.json and the change and compare
    files they name). Revenue is the hackathon's value: 12 x monthly fee + setup fee, summed over runs.
    """
    rows = []
    for path in sorted((ROOT / "reviews").glob("*/*_decision.json")):
        try:
            dec = json.loads(path.read_text())
            change = json.loads((ROOT / dec["change"]).read_text())
            cmp = json.loads((ROOT / dec["compare"]).read_text())["public"]
        except (KeyError, ValueError, OSError):
            continue
        hhmm = path.stem.split("_")[1]
        b, a, d = cmp["before"], cmp["after"], cmp["delta"]
        outcome = dec.get("outcome", "")
        rows.append({
            "decided_at": f"{hhmm[:2]}:{hhmm[2:]}",
            "cycle": a["label"],
            "problem": change.get("problem", ""),
            "change": change.get("spec", {}).get("summary", ""),
            "branch": change.get("branch_name", ""),
            "baseline": b["label"],
            "sales_before": b["sales"],
            "sales_after": a["sales"],
            "runs": a["runs"],
            "revenue_before": b["revenue"],
            "revenue_after": a["revenue"],
            "revenue_delta": d["revenue"],
            "sales_delta": d["sales"],
            "regressions": " ".join(cmp.get("regressions") or []),
            "gains": " ".join(cmp.get("gains") or []),
            "judge_veto": bool((dec.get("verdict") or {}).get("veto")),
            "outcome": "deployed" if outcome == "deployed" else "rolled back" if outcome.startswith("rolled") else outcome,
            "reason": next((g[5:] for g in dec.get("gate", []) if g.startswith("FAIL")), "gate passed" if dec.get("gate_pass") else ""),
        })
    rows.sort(key=lambda r: r["decided_at"])
    return rows


def changelog_events():
    path = ROOT / "CHANGELOG.md"
    events = []
    if not path.exists():
        return events
    # First coach: "### 2026-11-28 10:32 · cycle 1 · candidate ..." (times UTC)
    old = re.compile(r"^#{2,3} (\d{4}-\d{2}-\d{2})(?: (\d{2}:\d{2}))? · cycle (\d+) · (.+)$")
    # Team coach: "## v2 · 12:40 · deployed" (local time, no date)
    new = re.compile(r"^## v(\d+) · (\d{1,2}:\d{2}) · (.+)$")
    for line in path.read_text().splitlines():
        line = line.strip()
        m = old.match(line)
        if m:
            events.append({"coach": "first", "cycle": f"c{m.group(3)}", "date": m.group(1),
                           "time": m.group(2), "decision": m.group(4)})
            continue
        m = new.match(line)
        if m:
            events.append({"coach": "team", "cycle": f"v{m.group(1)}", "date": None,
                           "time": m.group(2), "decision": m.group(3)})
    return events


def main():
    key, base = load_env()
    api = Api(key, base)
    branches = items(api.get(f"/workflows/{WORKFLOW_ID}/branches"), "items")
    scen = scenario_runs(api, branches)
    dev_since = ts(os.environ.get("DASHBOARD_DEV_SINCE") or DEV_SINCE)

    labels = loop_labels()
    runs = []
    for r in list_runs(api):
        if r.get("status") != "completed":
            continue
        meta = scen.get(r["id"])
        if meta:
            branch = meta["branch"]
        else:
            # Runs outside the buyer scenarios ran on what development serves.
            # Don't map by branch head: several branches share the starting commit.
            branch = DEV_BRANCH_NAME if r.get("is_e2e_test") else f"{DEV_BRANCH_NAME} (deployed)"
        started = ts(r.get("timestamp"))
        if branch.startswith(DEV_BRANCH_NAME) and started and started < dev_since:
            continue
        s = agent_summary(api, r["id"])
        order = s["order"] or {}
        runs.append({
            "run_id": r["id"],
            "started_at": r.get("timestamp"),
            "branch": branch,
            "commit_id": (meta or {}).get("commit_id") or r.get("commit_id"),
            "buyer": (meta or {}).get("buyer", "unknown"),
            "buyer_label": (meta or {}).get("buyer_label", "unknown buyer"),
            "no_need": (meta or {}).get("no_need", False),
            "ordered": bool(s["order"]),
            "order_eur": order.get("eur") or 0,
            "plan_id": order.get("plan_id"),
            "extra_ids": order.get("extra_ids"),
            "discount_pct": order.get("discount_pct") or 0,
            "quote_eur": s["quote_eur"],
            "turns": s["turns"],
            "close_reason": s["close_reason"],
            "northstar_failed": (meta or {}).get("northstar_failed", False),
            "northstar_reason": (meta or {}).get("northstar_reason", ""),
            "loop_label": labels.get(r["id"], ""),
        })

    # A no-need buyer who orders will cancel: kept EUR is 0.
    for r in runs:
        r["kept_eur"] = 0 if r["no_need"] else r["order_eur"]

    runs.sort(key=lambda r: (r["branch"], r["commit_id"] or "", r["started_at"] or ""))
    batches, cur = [], None
    for r in runs:
        t = ts(r["started_at"])
        if (cur and cur["branch"] == r["branch"] and cur["commit_id"] == r["commit_id"]
                and t and cur["_last"] and (t - cur["_last"]).total_seconds() <= BATCH_GAP_S):
            cur["_runs"].append(r)
            cur["_last"] = t
            continue
        cur = {"branch": r["branch"], "commit_id": r["commit_id"], "_runs": [r], "_last": t}
        batches.append(cur)
    out_batches = []
    for b in batches:
        rs = b.pop("_runs")
        b.pop("_last")
        n = len(rs)
        kept = round(sum(r["kept_eur"] for r in rs), 2)
        bid = f"{b['branch']}@{(rs[0]['started_at'] or '')[:16]}#{(b['commit_id'] or '')[:13]}"
        for r in rs:
            r["batch_id"] = bid
        loop_label = max((r["loop_label"] for r in rs), key=lambda x: (x != "", sum(1 for r in rs if r["loop_label"] == x)))
        out_batches.append({
            "batch_id": bid,
            "loop_label": loop_label,
            "branch": b["branch"],
            "commit_id": b["commit_id"],
            "started_at": rs[0]["started_at"],
            "buyers": n,
            "orders": sum(r["ordered"] for r in rs),
            "sold_buyers": sum(1 for r in rs if r["ordered"]),
            "not_sold_buyers": sum(1 for r in rs if not r["ordered"]),
            "no_need_buyers": sum(1 for r in rs if r["no_need"]),
            "kept_eur": kept,
            "eur_per_buyer": round(kept / n, 2) if n else 0,
            "discounted_orders": sum(1 for r in rs if r["ordered"] and r["discount_pct"] > 0),
            "max_discount_pct": max((r["discount_pct"] for r in rs), default=0),
            "no_need_orders": sum(1 for r in rs if r["no_need"] and r["ordered"]),
            "northstar_fails": sum(r["northstar_failed"] for r in rs),
        })
    out_batches.sort(key=lambda b: b["started_at"])

    DATA.mkdir(parents=True, exist_ok=True)
    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "workflow_id": WORKFLOW_ID,
        "branches": [{"id": b["id"], "name": b["name"], "head_commit": b.get("head_commit"),
                      "forked_from_branch_id": b.get("forked_from_branch_id")} for b in branches],
        "batches": out_batches,
        "runs": runs,
        "events": changelog_events(),
        "cycles": loop_cycles(),
    }
    (DATA / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    for name, rows in (("batches.csv", out_batches), ("runs.csv", runs), ("events.csv", result["events"]),
                       ("cycles.csv", result["cycles"])):
        with open(DATA / name, "w", newline="") as f:
            if rows:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
    print(f"{len(branches)} branches · {len(out_batches)} batches · {len(runs)} runs → {DATA.relative_to(ROOT)}/")
    for b in out_batches:
        print(f"  {b['started_at'][:16]}  {b['branch']:<34} {b['buyers']:>3} buyers  "
              f"{b['orders']:>3} orders  €{b['eur_per_buyer']:>6.2f}/buyer")


if __name__ == "__main__":
    main()
