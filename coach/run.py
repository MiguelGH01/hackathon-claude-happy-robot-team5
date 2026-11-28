"""The coach loop: measure → diagnose → change → measure the branch → compare → decide → log, again.

Usage:
  uv run python run.py                      # dry run: everything except merge + deploy
  uv run python run.py --ship               # merge + deploy when the gate passes and the judge doesn't veto
  uv run python run.py --cycles 3 --budget 5 --repeats 2
  uv run python run.py --arch [phases checklist …]   # architecture search first (see arch.py)

Stops at 15:55 (last deploy), after --cycles cycles, or when spent API dollars pass --budget.
Per cycle it tries the diagnosis's problems in rank order; a deployed change starts a fresh
diagnosis on the new development-branch, a rolled-back one moves to the next problem.
State is the reviews index + runs/ files, so a crash can be resumed by running it again.
"""

import argparse
import asyncio
import json
from datetime import datetime

import change as change_step
import compare as compare_step
import decide as decide_step
import diagnose as diagnose_step
import hr
import journal
import measure as measure_step

DEADLINE = "15:55"
PARALLEL = 8  # 20 at once made HappyRobot answer errors (cycle 3)


def _late() -> bool:
    return datetime.now().strftime("%H:%M") >= DEADLINE


def _say(msg: str) -> None:
    print(f"\n[{datetime.now():%H:%M:%S}] ── {msg}", flush=True)


async def _measure(label: str, branch_id: str, repeats: int, prefix: str) -> dict:
    return await measure_step.measure(label, branch_id, repeats, prefix, None, PARALLEL)


def _has_runs(label: str) -> bool:
    try:
        return json.loads(journal.runs_file(label).read_text())["summary"]["runs"] > 0
    except FileNotFoundError:
        return False


def _pending_change() -> dict | None:
    """A change already applied on a branch but never decided (e.g. the loop stopped mid-cycle)."""
    entries = journal.load()
    decided = {p["title"] for e in entries for p in e.get("problems", []) if not str(p.get("status", "")).startswith("testing")}
    for e in reversed(entries):
        if e["kind"] == "change" and e.get("branch_id"):
            rec = json.loads((journal.REPO / e["file"].replace(".md", ".json")).read_text())
            rec["file"] = e["file"].replace(".md", ".json")
            return None if rec["problem"] in decided else rec
    return None


async def _test_and_decide(rec: dict, n: int, base: str, holdout_base: str, repeats: int, do_ship: bool) -> tuple[dict, str | None]:
    cand = f"c{n}"
    _say(f"measure {cand} on {rec['branch_name']}")
    await _measure(cand, rec["branch_id"], repeats, "P-")
    holdout_cand = None
    if _has_runs(holdout_base):
        holdout_cand = f"{cand}-holdout"
        await _measure(holdout_cand, rec["branch_id"], repeats, "H-")
    _say(f"compare {base} → {cand}")
    cmp = compare_step.compare(base, cand, holdout_base if holdout_cand else None, holdout_cand)
    regs = cmp["public"]["regressions"]
    if regs:
        # 2 runs per test is noisy: re-run each regressed test twice more before calling it a regression.
        _say(f"confirm regressions {regs} on {rec['branch_name']}")
        confirm = await measure_step.measure(f"{cand}-confirm", rec["branch_id"], repeats, "P-", regs, PARALLEL)
        sold = {r["test"] for r in confirm["rows"] if r.get("sale")}
        confirmed = [t for t in regs if t not in sold]
        cmp["public"]["regression_check"] = {"suspected": regs, "confirmed": confirmed, "noise": sorted(sold),
                                             "runs_file": str(journal.runs_file(f"{cand}-confirm").relative_to(journal.REPO))}
        cmp["public"]["regressions"] = confirmed
        path = journal.REPO / cmp["file"]
        path.write_text(json.dumps({k: v for k, v in cmp.items() if k != "file"}, indent=1))
        md = path.with_suffix(".md")
        md.write_text(md.read_text() + f"\n## Regression check\n- Suspected: {', '.join(regs)}\n"
                      f"- Re-run x{repeats}: confirmed {', '.join(confirmed) or 'none'} · noise (sold on re-run) {', '.join(sorted(sold)) or 'none'}\n")
        print(f"regressions confirmed: {confirmed or 'none'} · noise: {sorted(sold) or 'none'}")
    _say("decide")
    result = await decide_step.decide(rec["file"], cmp["file"], do_ship)
    result["cand"], result["holdout_cand"] = cand, holdout_cand
    return result, holdout_cand


async def loop(cycles: int, budget: float, repeats: int, do_ship: bool, base: str, arch: list[str] | None = None) -> None:
    spent = 0.0
    n = len([e for e in journal.load() if e["kind"] == "change"])  # continue numbering across restarts
    holdout_base = f"{base}-holdout"

    # Baseline on development-branch: public, and holdout if María's H- tests exist.
    if not _has_runs(base):
        _say(f"measure {base} on development-branch")
        await _measure(base, hr.DEV_BRANCH_ID, repeats, "P-")
    if not _has_runs(holdout_base):
        _say(f"measure {holdout_base} on development-branch")
        await _measure(holdout_base, hr.DEV_BRANCH_ID, repeats, "H-")
    if not _has_runs(holdout_base):
        print("WARNING: no holdout tests (H-*) in HappyRobot yet. The gate will refuse to ship.")

    if arch and not _late():
        import arch as arch_step
        _say(f"architecture search: {', '.join(arch)}")
        res = await arch_step.search(arch, base, repeats, do_ship, dry=False)
        spent += sum(r.get("cost_usd", 0) for r in res["ranked"])
        if res["deployed"]:
            base = res["deployed"]["base"]
            holdout_base = res["deployed"]["holdout"] or holdout_base
            _say(f"architecture {res['winner']['archetype']} deployed: baseline now `{base}`")

    problems, problem_no = None, 0
    pending = _pending_change()
    if pending and not _late():
        _say(f"resume: measure and decide the pending change on {pending['branch_name']}")
        result, holdout_cand = await _test_and_decide(pending, n, base, holdout_base, repeats, do_ship)
        spent += result.get("judge_cost_usd", 0)
        if result["outcome"] == "deployed":
            base, holdout_base = result["cand"], holdout_cand or holdout_base
        cycles -= 1

    for _ in range(cycles):
        if _late():
            _say(f"past {DEADLINE}: stop"); break
        if spent >= budget:
            _say(f"budget ${budget} reached (${spent:.2f}): stop"); break

        if problems is None or problem_no >= len(problems):
            _say(f"diagnose {base}")
            d = await diagnose_step.diagnose(base, hr.DEV_BRANCH_ID)
            spent += diagnose_step.LAST.get("cost_usd", 0)
            problems, problem_no = d.problems, 0
            if not problems:
                _say("no backed problem left: stop"); break

        problem_no += 1
        n += 1
        _say(f"cycle {n}: change for problem {problem_no}: {problems[problem_no - 1].title}")
        rec = await change_step.change(base, problem_no)
        spent += rec.get("cost_usd", 0)
        if not rec.get("branch_id"):
            _say(f"change not applied ({rec['status']}): next problem"); continue

        result, holdout_cand = await _test_and_decide(rec, n, base, holdout_base, repeats, do_ship)
        spent += result.get("judge_cost_usd", 0)
        print(f"spent so far: ${spent:.2f}")

        if result["outcome"] == "deployed":
            # development-branch now runs the candidate: it becomes the new baseline.
            base, holdout_base = result["cand"], holdout_cand or holdout_base
            problems = None
    _say(f"loop done · spent ${spent:.2f} · baseline now `{base}`")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cycles", type=int, default=3)
    p.add_argument("--budget", type=float, default=5.0, help="max API dollars for this run")
    p.add_argument("--repeats", type=int, default=2)
    p.add_argument("--base", default="baseline", help="label of the batch that measures development-branch now")
    p.add_argument("--ship", action="store_true")
    p.add_argument("--arch", nargs="*", metavar="ARCHETYPE",
                   help="run an architecture search first (prompt-only); no names = all archetypes (see arch.py --list)")
    a = p.parse_args()
    arch = None
    if a.arch is not None:
        import arch as arch_step
        arch = a.arch or sorted(arch_step.ARCHETYPES)
    asyncio.run(loop(a.cycles, a.budget, a.repeats, a.ship, a.base, arch))


if __name__ == "__main__":
    main()
