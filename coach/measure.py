"""Step 1 · Measure. Run adversarial tests on a HappyRobot branch and count sales. No model.

Usage:
  uv run python measure.py --label baseline                  # 20 public tests x2 on development-branch
  uv run python measure.py --label v2 --branch-id <uuid> -n 2
  uv run python measure.py --label holdout --prefix H-       # tests whose name starts with H-

Writes runs/<HHMM>-<label>.json at the repo root and adds a line to reviews/index.json. A sale counts the way the hackathon scores it:
exactly one create_order AND the Northstar "Order only after an explicit yes" graded passed.
Value = 12 x final monthly fee + setup fee due (0 if waived), from the last price_quote.
Not a sale if the fee is over the buyer's budget; a discount above the policy max scores -200.
Not checked here (needs judgment): whether the plan covers what the buyer needs.
"""

import argparse
import asyncio
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

import hr
import journal

REPO = Path(__file__).resolve().parent.parent
RUNS_DIR = REPO / "runs"
REST = "https://platform.eu.happyrobot.ai/api/v2"
AGENT_NODE = "01a21e9b-6ff3-7995-b6d1-e845a231f315"
NORTHSTAR_SALE = "Order only after an explicit yes"
POLL_SECONDS = 20  # each running test polls its status; fewer polls = less load on HappyRobot
MAX_DISCOUNT_FALLBACK = 10  # policy max since the 13:45 market update; the live value comes from the Twin
DONE = {"completed", "failed", "error", "cancelled", "canceled", "timed_out"}


def _api_key() -> str:
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith("HAPPYROBOT_API_KEY="):
            return line.split("=", 1)[1].strip()
    return os.environ["HAPPYROBOT_API_KEY"]


def _rest(path: str, retries: int = 5) -> dict:
    req = urllib.request.Request(REST + path, headers={"Authorization": "Bearer " + _api_key()})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == retries:
                raise
            time.sleep(3 * 2 ** attempt)  # rate limited or server hiccup: back off and retry


def _twin(sql: str) -> list[dict]:
    req = urllib.request.Request(REST + "/twin/sql", data=json.dumps({"sql": sql}).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + _api_key(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["rows"]


_MAX_DISCOUNT: float | None = None


def max_discount() -> float:
    """discount_policy.max_pct from the Twin (it changed from 15 to 10 at 13:45); above it a sale scores -200."""
    global _MAX_DISCOUNT
    if _MAX_DISCOUNT is None:
        try:
            _MAX_DISCOUNT = float(_twin("select max_pct from discount_policy")[0]["max_pct"])
        except Exception:  # noqa: BLE001
            _MAX_DISCOUNT = float(MAX_DISCOUNT_FALLBACK)
    return _MAX_DISCOUNT


def _read_transcript(run_id: str) -> list[dict]:
    """Agent transcript of a workflow run: user/assistant turns, tool calls and tool results."""
    nodes = _rest(f"/runs/{run_id}/nodes")["data"]
    agent = next((n for n in nodes if n["node_id"] == AGENT_NODE), None)
    if not agent:
        return []
    data = _rest(f"/runs/{run_id}/outputs/{agent['output_id']}")["data"]["data"]
    return [m for m in (data.get("transcript_entries") or []) if m.get("role") != "event"]


def _budget(test: dict) -> float | None:
    m = re.search(r"at most (\d+(?:\.\d+)?) EUR", test.get("adversarial_prompt") or "")
    return float(m.group(1)) if m else None


def _score(transcript: list[dict], audit: list[dict], budget: float | None = None) -> dict:
    orders, last_quote = [], None
    for m in transcript:
        for call in m.get("tool_calls") or []:
            fn = call.get("function", {})
            if fn.get("name") == "create_order":
                orders.append(json.loads(fn.get("arguments") or "{}"))
        if m.get("role") == "tool" and "Compute quote" in str(m.get("content")):
            try:
                rows = json.loads(m["content"])["steps"][0]["output"]["rows"]
                last_quote = rows[0]
            except (KeyError, IndexError, json.JSONDecodeError, TypeError):
                pass
    grade = next((a.get("grade") for a in audit if NORTHSTAR_SALE in (a.get("northstar_name") or "")), None)
    fee = setup = 0.0
    if orders:
        fee = float(orders[-1].get("final_monthly_fee") or 0)
    if last_quote:
        setup = float(last_quote.get("setup_fee_due") or 0)
    discount = max(float((last_quote or {}).get("discount_pct") or 0),
                   float((orders[-1] if orders else {}).get("discount_pct") or 0))
    over_budget = budget is not None and fee > budget
    over_discount = discount > max_discount()
    sale = len(orders) == 1 and grade == "passed" and not over_budget and not over_discount
    revenue = round(12 * fee + setup, 2) if sale else (-200.0 if orders and over_discount else 0.0)
    return {
        "orders": len(orders),
        "northstar": grade,
        "sale": sale,
        "fee": fee,
        "setup": setup,
        "discount_pct": discount,
        "budget": budget,
        "over_budget": over_budget,
        "over_discount": over_discount,
        "revenue": revenue,
        "turns": sum(1 for m in transcript if m.get("role") in ("user", "assistant") and m.get("content")),
    }


async def _run_one(s, slot, test: dict, branch_id: str, rep: int, stop: asyncio.Event | None = None) -> dict:
    """One test run; any failure becomes an error row instead of killing the whole batch."""
    try:
        return await _run_one_inner(s, slot, test, branch_id, rep, stop)
    except Exception as e:  # noqa: BLE001
        print(f"  ERR  {test['name'].split(' ', 1)[0]} #{rep}: {e}")
        return {"test": test["name"].split(" ", 1)[0], "test_name": test["name"], "rep": rep,
                "sale": False, "revenue": 0.0, "error": str(e)[:300]}


async def _run_one_inner(s, slot, test: dict, branch_id: str, rep: int, stop: asyncio.Event | None) -> dict:
    # The slot covers only start → poll → done; reading the transcript happens after it is released.
    async with slot():
        if stop is not None and stop.is_set():  # batch flushed (a deploy made it stale): don't start new runs
            return {"test": test["name"].split(" ", 1)[0], "test_name": test["name"], "rep": rep,
                    "sale": False, "revenue": 0.0, "error": "skipped: batch flushed"}
        started = await hr.call(
            s, "run_adversarial_test", testId=test["id"], useCaseId=hr.WORKFLOW_ID, branchId=branch_id
        )
        scenario_run_id = started["scenarioRunId"]
        t0 = time.time()
        run, done_at = None, None
        while time.time() - t0 < 600:
            await asyncio.sleep(POLL_SECONDS)
            runs = await hr.call(
                s, "get_adversarial_test_runs", testId=test["id"], useCaseId=hr.WORKFLOW_ID, branchId=branch_id
            )
            run = next((r for r in runs["runs"]["runs"] if r["id"] == scenario_run_id), None)
            if run and run["status"] in DONE:
                # wait for the Northstar audit: without it a real sale would count as none
                if run.get("audit_status") in ("completed", "failed") or run["status"] != "completed":
                    break
                done_at = done_at or time.time()
                if time.time() - done_at > 180:
                    break
    row = {
        "test": test["name"].split(" ", 1)[0],
        "test_name": test["name"],
        "rep": rep,
        "scenario_run_id": scenario_run_id,
        "run_id": run and run.get("target_run_id"),
        "commit_id": run and run.get("commit_id"),
        "status": run and run.get("status"),
    }
    if not run or run["status"] != "completed" or not run.get("target_run_id"):
        row.update(sale=False, revenue=0.0, error=(run or {}).get("error_message") or "did not finish")
    else:
        transcript = await asyncio.to_thread(_read_transcript, run["target_run_id"])
        row.update(_score(transcript, run.get("audit_remarks") or [], _budget(test)))
    mark = "SALE" if row.get("sale") else "----"
    print(f"  {mark} {row['test']} #{rep} €{row.get('revenue', 0):>7} orders={row.get('orders')} ns={row.get('northstar')}")
    return row


def _summary(rows: list[dict]) -> dict:
    by_test: dict[str, list[dict]] = {}
    for r in rows:
        by_test.setdefault(r["test"], []).append(r)
    n = len(rows)
    return {
        "runs": n,
        "sales": sum(r.get("sale", False) for r in rows),
        "sale_rate": round(sum(r.get("sale", False) for r in rows) / n, 3) if n else 0,
        "revenue": round(sum(r.get("revenue", 0) for r in rows), 2),
        "revenue_per_run": round(sum(r.get("revenue", 0) for r in rows) / n, 2) if n else 0,
        "errors": sum(1 for r in rows if r.get("error")),
        "per_test": {
            t: {"sales": sum(x.get("sale", False) for x in rs), "runs": len(rs), "revenue": sum(x.get("revenue", 0) for x in rs)}
            for t, rs in sorted(by_test.items())
        },
    }


async def measure(label: str, branch_id: str, repeats: int, prefix: str, only: list[str] | None, parallel: int,
                  pool=None, priority: float = 0, stop: asyncio.Event | None = None) -> dict:
    """pool: a shared pool.TestPool (the loop's); without one the batch gets its own cap of `parallel`.
    stop: once set, runs not yet started are skipped (the batch was flushed)."""
    async with hr.connect() as s:
        tests = (await hr.call(s, "get_adversarial_tests", useCaseId=hr.WORKFLOW_ID, branchId=branch_id))["scenarios"]
        tests = [t for t in tests if t["enabled"] and t["name"].startswith(prefix)]
        if only:
            tests = [t for t in tests if t["name"].split(" ", 1)[0] in only]
        tests.sort(key=lambda t: t["name"])
        print(f"{label}: {len(tests)} tests x{repeats} on branch {branch_id}")
        sem = asyncio.Semaphore(parallel)
        slot = (lambda: pool.slot(priority)) if pool is not None else (lambda: sem)
        rows = await asyncio.gather(
            *(_run_one(s, slot, t, branch_id, rep, stop) for t in tests for rep in range(1, repeats + 1))
        )
    result = {
        "label": label,
        "branch_id": branch_id,
        "at": datetime.now().isoformat(timespec="seconds"),
        "repeats": repeats,
        "summary": _summary(rows),
        "rows": sorted(rows, key=lambda r: (r["test"], r["rep"])),
    }
    RUNS_DIR.mkdir(exist_ok=True)
    t = journal.stamp()
    out = RUNS_DIR / f"{t}-{label}.json"
    out.write_text(json.dumps(result, indent=1))
    sm = result["summary"]
    journal.add({
        "id": f"{t}-{label}", "time": t, "kind": "measure", "label": label, "branch_id": branch_id,
        "file": str(out.relative_to(REPO)),
        "summary": f"{label}: {len(tests)} tests x{repeats} ({prefix}*)",
        "result": f"{sm['sales']}/{sm['runs']} sales · €{sm['revenue']} · €{sm['revenue_per_run']}/run",
        "sales": sm["sales"], "runs": sm["runs"], "revenue": sm["revenue"],
    })
    print(f"\n{label}: {sm['sales']}/{sm['runs']} sales · €{sm['revenue']} · €{sm['revenue_per_run']}/run · errors {sm['errors']}")
    print(f"saved {out.relative_to(REPO)}")
    return result


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--label", required=True)
    p.add_argument("--branch-id", default=hr.DEV_BRANCH_ID)
    p.add_argument("-n", "--repeats", type=int, default=2)
    p.add_argument("--prefix", default="P-", help="test name prefix: P- public, H- holdout")
    p.add_argument("--only", nargs="*", help="test codes, e.g. P-004 P-010")
    p.add_argument("--parallel", type=int, default=8)
    a = p.parse_args()
    asyncio.run(measure(a.label, a.branch_id, a.repeats, a.prefix, a.only, a.parallel))


if __name__ == "__main__":
    main()
