"""Offline check of the pipelined loop's scheduling (no HappyRobot, no model, no keys).

  uv run python test_pipeline.py

Fakes measure / change / compare / decide / diagnose with short sleeps and checks only the plumbing:
the shared pool's cap, prepare overlapping execute, in-order retire, flush on deploy, --depth 1.
It says nothing about sales: that proof only comes from real runs on HappyRobot.
"""

import asyncio
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

import change as change_step
import compare as compare_step
import decide as decide_step
import diagnose as diagnose_step
import journal
import measure as measure_step
import pool as pool_step
import run

RUNS_PER_BATCH = 20
EVENTS: list[tuple[float, str]] = []
STARTED: dict[str, int] = {}


def ev(what: str) -> None:
    EVENTS.append((time.monotonic(), what))


def first(what: str) -> float:
    return next(t for t, w in EVENTS if w == what)


def setup(deploy: set[str]) -> None:
    EVENTS.clear(); STARTED.clear()
    tmp = Path(tempfile.mkdtemp())
    journal.REPO, journal.RUNS, journal.REVIEWS = tmp, tmp / "runs", tmp / "reviews"
    journal.INDEX_JSON, journal.INDEX_MD = tmp / "reviews/index.json", tmp / "reviews/INDEX.md"
    pool_step.POOL = pool_step.TestPool(8)
    run.USE_HOLDOUT, run.FORWARD_BASELINE = False, False
    run._late = lambda *a, **k: False
    run.USE_FINAL = False  # the final check reads real reviews and ships: kept out of the scheduling test
    bases = iter(f"dev{i}" for i in range(1, 99))

    async def baseline(repeats):
        return next(bases)

    async def measure(label, branch_id, repeats, prefix, only, parallel, pool=None, priority=0, stop=None):
        ev(f"measure {label} start")
        STARTED[label] = 0

        async def one():
            async with pool.slot(priority):
                if stop is not None and stop.is_set():
                    return {"error": "skipped"}
                STARTED[label] += 1
                await asyncio.sleep(0.02)
                return {"sale": False}
        rows = await asyncio.gather(*(one() for _ in range(RUNS_PER_BATCH)))
        ev(f"measure {label} end")
        return {"rows": rows}

    async def change(label, problem_no, diagnosis=None):
        ev(f"prepare p{problem_no}@{label} start")
        await asyncio.sleep(0.05)  # Sonnet + pre-check
        ev(f"prepare p{problem_no}@{label} end")
        return {"branch_id": f"b-{label}-{problem_no}", "branch_name": f"coach-{label}-{problem_no}",
                "problem": f"problem {problem_no} of {label}", "problem_no": problem_no, "cost_usd": 0.0,
                "status": "applied", "file": f"reviews/{label}-{problem_no}.json"}

    def compare(base, cand, *_):
        return {"public": {"regressions": []}, "file": f"{cand}.json", "base": base}

    async def decide(change_path, compare_path, do_ship, require_holdout=False):
        cand = compare_path.removesuffix(".json")
        ev(f"retire {cand}")
        return {"outcome": "deployed" if cand in deploy else "rolled back", "judge_cost_usd": 0.0}

    async def diagnose(label, branch_id):
        ev(f"diagnose {label}")
        diagnose_step.LAST.update(file=f"reviews/{label}.json", cost_usd=0.0)
        return SimpleNamespace(problems=[SimpleNamespace(title=f"problem {i}") for i in range(1, 4)])

    run._baseline = baseline
    measure_step.measure = measure
    run._measure = lambda label, b, r, p, priority=pool_step.BASELINE, stop=None, branch_name=None: measure(label, b, r, p, None, 8, pool_step.POOL, priority, stop)
    change_step.change = change
    compare_step.compare = compare
    decide_step.decide = decide
    diagnose_step.diagnose = diagnose


def retired() -> list[str]:
    return [w.split()[1] for _, w in EVENTS if w.startswith("retire")]


async def main() -> None:
    # 1. depth 2, no deploy: overlap, cap, order
    setup(deploy=set())
    await run.loop(cycles=4, budget=99, repeats=2, do_ship=False, base=None, depth=2)
    assert pool_step.POOL.peak <= 8, pool_step.POOL.peak
    assert retired() == ["c1", "c2", "c3", "c4"], retired()
    assert first("prepare p2@dev1 start") < first("measure c1 end"), "prepare k+1 must overlap measure k"
    assert first("measure c2 start") < first("retire c1"), "candidate 2 runs while candidate 1 is decided"
    print("ok  depth 2: overlap, in-order retire, peak", pool_step.POOL.peak, "·", pool_step.POOL.line())

    # 2. depth 2, c1 deploys: c2 is flushed, re-diagnosis on the new baseline
    setup(deploy={"c1"})
    await run.loop(cycles=3, budget=99, repeats=2, do_ship=True, base=None, depth=2)
    await asyncio.sleep(0.2)  # let the flushed task finish its started runs
    assert "c2" not in retired(), retired()
    assert STARTED.get("c2", 0) < RUNS_PER_BATCH, STARTED
    assert any(e["kind"] == "flush" and e["label"] == "c2" for e in journal.load()), "flush logged"
    assert first("diagnose dev2") > first("retire c1"), "re-diagnose the new baseline after the deploy"
    assert "prepare p1@dev2 start" in [w for _, w in EVENTS], "next change built from the new baseline"
    print("ok  flush: c2 started", STARTED.get("c2", 0), "of", RUNS_PER_BATCH, "runs, logged superseded")

    # 3. depth 1: strictly sequential
    setup(deploy=set())
    await run.loop(cycles=3, budget=99, repeats=2, do_ship=False, base=None, depth=1)
    assert first("prepare p2@dev1 start") > first("retire c1")
    assert first("prepare p3@dev1 start") > first("retire c2")
    assert retired() == ["c1", "c2", "c3"]
    print("ok  depth 1: sequential")


if __name__ == "__main__":
    asyncio.run(main())
