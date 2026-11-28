"""Score the hackathon's own runs: the zz-scorer-public-* branches the organizers create to grade
what is deployed on development. No model. Run from coach/ (uses its MCP client):

  cd coach && uv run python ../dashboard/scorer.py

Writes dashboard/data/scorer.json: one batch per zz branch, with the agent version it graded and one
row per run, scored like coach/measure.py (create_order once + Northstar passed + within budget +
discount within policy; value 12 x fee + setup due). Policy max is 15 % before the 13:45 market update
and 10 % after it (Twin discount_policy).
"""

import asyncio
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "coach"))
import hr  # noqa: E402
import measure  # noqa: E402

OUT = ROOT / "dashboard" / "data" / "scorer.json"
MARKET_UPDATE_UTC = datetime(2026, 11, 28, 12, 45, tzinfo=timezone.utc)  # 13:45 Madrid
LOCAL = timedelta(hours=1)

# Agent versions on development: commits that changed the sales agent (tests-only commits keep it).
AGENT_VERSIONS = [  # (commit suffix, label)
    ("d2739fcc", "v1 · starting agent"),
    ("9edfc54f", "v1 · starting agent"),          # + team test suites, agent unchanged
    ("af5290fc", "v4 · needs-matching (coach c3)"),
    ("b5754ce9", "v4 · needs-matching (coach c3)"),  # + BlueWave test buyers, agent unchanged
]


def version_of(commit: str) -> str:
    return next((v for c, v in AGENT_VERSIONS if commit.endswith(c)), f"unknown ({commit[-8:]})")


async def score_branch(s, br: dict) -> dict:
    tests = (await hr.call(s, "get_adversarial_tests", useCaseId=hr.WORKFLOW_ID, branchId=br["id"]))["scenarios"]
    tests = [t for t in tests if t["name"].startswith("P-")]  # the scorer grades the 20 public buyers
    sem = asyncio.Semaphore(8)

    async def one_test(t):
        async with sem:
            runs = (await hr.call(s, "get_adversarial_test_runs", testId=t["id"], useCaseId=hr.WORKFLOW_ID, branchId=br["id"]))["runs"]["runs"]
            out = []
            for r in runs:
                if r.get("status") != "completed" or not r.get("target_run_id"):
                    continue
                started = datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))
                max_disc = 15 if started < MARKET_UPDATE_UTC else 10
                transcript = await asyncio.to_thread(measure._read_transcript, r["target_run_id"])
                sc = measure._score(transcript, r.get("audit_remarks") or [], measure._budget(t))
                if sc["discount_pct"] > max_disc and sc["orders"]:
                    sc.update(sale=False, over_discount=True, revenue=-200.0)
                out.append({"test": t["name"].split(" ", 1)[0], "test_name": t["name"], "run_id": r["target_run_id"],
                            "started_at": r["created_at"], **sc})
            print(f"    {br['name'][-15:]} {t['name'][:5]} {len(out)} run(s)", flush=True)
            return out

    rows = [r for rs in await asyncio.gather(*(one_test(t) for t in tests)) for r in rs]
    head = br["head_commit"]
    first = min((r["started_at"] for r in rows), default=None)
    local = (datetime.fromisoformat(first.replace("Z", "+00:00")) + LOCAL).strftime("%H:%M") if first else None
    n = len(rows)
    return {
        "branch": br["name"], "branch_id": br["id"], "graded_commit": head, "agent_version": version_of(head),
        "time": local, "runs": n, "sales": sum(r["sale"] for r in rows),
        "revenue": round(sum(r["revenue"] for r in rows), 2),
        "eur_per_round": round(sum(r["revenue"] for r in rows) / n * 20, 2) if n else 0,
        "rows": sorted(rows, key=lambda r: r["test"]),
    }


async def main() -> None:
    branches = measure._rest(f"/workflows/{hr.WORKFLOW_ID}/branches")
    zz = sorted((b for b in branches if b["name"].startswith("zz-scorer")), key=lambda b: b["name"])
    async with hr.connect() as s:
        batches = []
        for b in zz:
            print(f"  scoring {b['name']}", flush=True)
            batches.append(await score_branch(s, b))
    OUT.write_text(json.dumps({"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "batches": batches}, indent=1))
    for b in batches:
        print(f"  {b['time']} {b['branch']:<34} {b['agent_version']:<32} {b['sales']:>3}/{b['runs']:<3} €{b['eur_per_round']:>9.2f}/round")


if __name__ == "__main__":
    asyncio.run(main())
