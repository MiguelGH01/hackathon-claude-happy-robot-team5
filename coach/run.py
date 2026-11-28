"""The coach loop: measure → diagnose → change → measure the branch → compare → decide → log, again.

Usage:
  uv run python run.py                      # dry run: everything except merge + deploy
  uv run python run.py --ship               # merge + deploy when the gate passes and the judge doesn't veto
  uv run python run.py --cycles 3 --budget 5 --repeats 2
  uv run python run.py --no-holdout         # skip María's H- buyers (by default they are measured and gate)
  uv run python run.py --arch [phases checklist …]   # architecture search first (see arch.py)
  uv run python run.py --depth 1            # no pipelining: one candidate at a time

Stops at 15:55 (last deploy), after --cycles cycles, or when spent API dollars pass --budget.
Per cycle it tries the diagnosis's problems in rank order; a deployed change starts a fresh
diagnosis on the new development-branch, a rolled-back one moves to the next problem.
State is the reviews index + runs/ files, so a crash can be resumed by running it again.

Pipelined (--depth, default 2), because HappyRobot's test system is the bottleneck:
  issue    prepare the change for problem k+1 (Sonnet + pre-check, a branch) while candidate k runs its tests
  execute  every batch takes its test slots from one shared pool (pool.POOL, 8 runs at once)
  retire   candidates are compared and decided strictly in issue order (CHANGELOG order stays stable)
  flush    a deploy makes younger candidates stale (branched from the old development): they stop
           starting runs, are logged as superseded, and the next diagnosis starts from the new baseline
  forward  after a deploy, the winner's own batch is the new baseline if development now has exactly the
           branch's prompt, tools and initial message (on since v3.4 to save a re-measure; the winning batch
           is optimistically biased, so --no-forward measures development fresh instead)
--depth 1 is the old sequential loop.
"""

import argparse
import asyncio
import json
from collections import deque
from datetime import datetime

import change as change_step
import compare as compare_step
import context
import decide as decide_step
import diagnose as diagnose_step
import hr
import journal
import measure as measure_step
import sys

if __name__ == "__main__":  # arch.py does `import run`: make it this module, so it sees this run's options (--no-holdout, ...)
    sys.modules["run"] = sys.modules[__name__]
import pool as pool_step

DEADLINE = "15:55"
USE_HOLDOUT = True  # measure the H- buyers and require them in the gate (off with --no-holdout)
PARALLEL = 20  # the shared pool's size; 20 ran clean at 14:09-14:27 (dev-public 1 error in 40, c4 0 in 80) with another batch running
CONFIRM_REGRESSIONS = False  # --confirm: re-run each regressed buyer before counting it (a lone batch of 1-4 tests)
FORWARD_BASELINE = True  # after a deploy, the winner's own batch is the new baseline (--no-forward: re-measure development)


def _late(reserve_min: int = 0) -> bool:
    """Past DEADLINE, or within `reserve_min` minutes of it (time kept for the final check)."""
    h, m = map(int, DEADLINE.split(":"))
    cut = h * 60 + m - reserve_min
    return datetime.now().hour * 60 + datetime.now().minute >= cut


USE_FINAL = True  # --no-final: skip the final check (ship the best measured candidate, then try merges onto it)
FINAL_RESERVE = 6  # minutes before DEADLINE when no new cycle starts, so the final check has time
FINAL_MERGES = 2  # merges tried on top of the final winner


async def _final_check(base: str, do_ship: bool) -> None:
    """End of the run: ship the best candidate measured on `base` that the judge didn't veto (none ships if
    one already did in this run), then merge the next best ones onto it, each measured and gated like any change."""
    import merge as merge_step
    import ship_best as ship_best_step
    _say(f"final check: best measured candidate on {base}")
    res = await ship_best_step.main(base, dry=not do_ship)
    win = res and res.get("winner")
    if not win:
        _say("final check: nothing to ship"); return
    if not res.get("shipped"):
        _say(f"final check: would ship {win['cand']} (dry run)"); return
    _say(f"final check: shipped {win['cand']} ({win['sales']:+d} sales, €{win['revenue']:+.0f})")
    live = win["cand"]
    for c in res["ranked"][:FINAL_MERGES]:
        if _late():
            _say(f"final check: past {DEADLINE}, no more merges"); break
        _say(f"final check: merge {c['cand']} onto {live}")
        try:
            r = await merge_step.main(c["change"], live, do_ship)
        except Exception as e:  # noqa: BLE001 - a failed merge leaves what is live untouched
            _say(f"final check: merge {c['cand']} failed: {str(e)[:120]}"); continue
        if r and r.get("outcome") == "deployed":
            live = r["label"]
            _say(f"final check: merge with {c['cand']} deployed")


RUN_ID = datetime.now().strftime("%H:%M")
LIVE_CSV = journal.REPO / "dashboard" / "data" / "live.csv"  # the Scoreboard's "Coach run in progress" (dashboard/live.py)


def _say(msg: str) -> None:
    """Print a step and append it to dashboard/data/live.csv."""
    now = datetime.now()
    print(f"\n[{now:%H:%M:%S}] ── {msg}", flush=True)
    try:
        import csv
        new = not LIVE_CSV.exists()
        with LIVE_CSV.open("a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["run", "time", "step", "detail"])
            w.writerow([RUN_ID, f"{now:%H:%M:%S}", msg.split(" ", 1)[0].strip(":"), msg])
    except OSError:
        pass


async def _measure(label: str, branch_id: str, repeats: int, prefix: str,
                   priority: float = pool_step.BASELINE, stop: asyncio.Event | None = None,
                   branch_name: str | None = None) -> dict:
    return await measure_step.measure(label, branch_id, repeats, prefix, None, PARALLEL,
                                      pool=pool_step.POOL, priority=priority, stop=stop, branch_name=branch_name)


def _has_runs(label: str) -> bool:
    try:
        return json.loads(journal.runs_file(label).read_text())["summary"]["runs"] > 0
    except FileNotFoundError:
        return False


def _pending_changes(base: str) -> list[dict]:
    """Changes applied on a branch but never decided (the loop stopped mid-cycle), oldest first.

    With the pipeline several can be pending. Only changes made from the current baseline are resumed:
    one made from an older baseline was branched from an older development and is stale.
    """
    entries = journal.load()
    decided = {p["title"] for e in entries for p in e.get("problems", []) if not str(p.get("status", "")).startswith("testing")}
    out, seen = [], set()
    for e in entries:
        if e["kind"] == "change" and e.get("branch_id") and e.get("label") == base:
            rec = json.loads((journal.REPO / e["file"].replace(".md", ".json")).read_text())
            rec["file"] = e["file"].replace(".md", ".json")
            if rec["problem"] not in decided and rec["problem"] not in seen:
                seen.add(rec["problem"]); out.append(rec)
    return out


async def _execute(rec: dict, cand: str, holdout_base: str, repeats: int,
                   priority: float = pool_step.CANDIDATE, stop: asyncio.Event | None = None) -> str | None:
    """Execute stage: the candidate's test batches (public, + holdout), through the shared pool."""
    _say(f"measure {cand} on {rec['branch_name']}")
    await _measure(cand, rec["branch_id"], repeats, "P-", priority, stop, rec["branch_name"])
    holdout_cand = None
    if USE_HOLDOUT and _has_runs(holdout_base) and not (stop and stop.is_set()):
        holdout_cand = f"{cand}-holdout"
        await _measure(holdout_cand, rec["branch_id"], repeats, "H-", priority, stop, rec["branch_name"])
    return holdout_cand


async def _test_and_decide(rec: dict, n, base: str, holdout_base: str, repeats: int, do_ship: bool) -> tuple[dict, str | None]:
    cand = f"c{n}"
    holdout_cand = await _execute(rec, cand, holdout_base, repeats)
    return await _retire(rec, cand, holdout_cand, base, holdout_base, repeats, do_ship)


async def _retire(rec: dict, cand: str, holdout_cand: str | None, base: str, holdout_base: str, repeats: int,
                  do_ship: bool) -> tuple[dict, str | None]:
    """Retire stage: compare → confirm suspected regressions → decide (gate, judge, ship)."""
    _say(f"compare {base} → {cand}")
    cmp = compare_step.compare(base, cand, holdout_base if holdout_cand else None, holdout_cand)
    regs = cmp["public"]["regressions"]
    if regs and CONFIRM_REGRESSIONS:
        # 2 runs per test is noisy: re-run each regressed test twice more before calling it a regression.
        _say(f"confirm regressions {regs} on {rec['branch_name']}")
        confirm = await measure_step.measure(f"{cand}-confirm", rec["branch_id"], repeats, "P-", regs, PARALLEL,
                                             pool=pool_step.POOL, priority=pool_step.CONFIRM, branch_name=rec["branch_name"])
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
    result = await decide_step.decide(rec["file"], cmp["file"], do_ship, USE_HOLDOUT)
    result["cand"], result["holdout_cand"] = cand, holdout_cand
    return result, holdout_cand


def _dev_commit() -> str:
    """The commit development-branch's tests run against right now (its working commit)."""
    branches = measure_step._rest(f"/workflows/{hr.WORKFLOW_ID}/branches")
    return next(b["working_commit"] for b in branches if b["id"] == hr.DEV_BRANCH_ID)


def _batch_commit(path) -> str | None:
    rows = json.loads(path.read_text()).get("rows", [])
    commits = [r.get("commit_id") for r in rows if r.get("commit_id")]
    return max(set(commits), key=commits.count) if commits else None


async def _baseline(repeats: int) -> str:
    """Label of a batch that measured development-branch AT ITS CURRENT COMMIT; measures one if none.

    Every push to development (a coach deploy, a teammate's merge, new tests) changes the commit, so the
    next comparison starts from a fresh measurement of what is live, never from an older one.
    """
    commit = await asyncio.to_thread(_dev_commit)
    for path in sorted(journal.RUNS.glob("[0-9][0-9][0-9][0-9]-*.json"), reverse=True):
        d = json.loads(path.read_text())
        label = d.get("label", "")
        if d.get("branch_id") != hr.DEV_BRANCH_ID or label.endswith(("-holdout", "-confirm", "-training")) or not d.get("rows"):
            continue
        if not all("lost" in r for r in d["rows"] if not r.get("error")) or any(r["test"].startswith("T-") for r in d["rows"]):
            continue  # scored before the jury rules (no "lost" reason) or mixed with training buyers: not comparable
        if d.get("repeats") != repeats:
            continue  # a baseline with another number of runs per buyer doesn't compare
        if _batch_commit(path) == commit:
            print(f"baseline `{label}` matches development's commit {commit[-8:]}")
            await _training(label)
            return label
    label = f"dev-{journal.stamp()}"
    _say(f"development is at {commit[-8:]}, no measurement of it yet: measure {label}")
    await _measure(label, hr.DEV_BRANCH_ID, repeats, "P-")
    await _training(label)
    return label


USE_TRAINING = True  # --no-training: skip the T- batch (the diagnosis still reads one already measured)


async def _training(base: str) -> None:
    """The training buyers (T-, 1 run each) on the baseline, for the diagnosis only (compare/gate don't use them)."""
    if USE_TRAINING and not _has_runs(f"{base}-training"):
        _say(f"measure {base}-training: training buyers (T-) x1 for the diagnosis")
        await _measure(f"{base}-training", hr.DEV_BRANCH_ID, 1, "T-")


class Candidate:
    """One change in flight: prepare (change → branch), then execute (its test batches)."""

    def __init__(self, n: int, problem_no, title: str, base: str, diagnosis: str | None) -> None:
        self.n, self.problem_no, self.title, self.base, self.diagnosis = n, problem_no, title, base, diagnosis
        self.cand = f"c{n}"
        self.stop = asyncio.Event()  # set by a flush: start no more runs
        self.task: asyncio.Task | None = None
        self.flushed_by: str | None = None


async def _prepare_and_execute(c: Candidate, holdout_base: str, repeats: int) -> dict:
    _say(f"prepare {c.cand}: change for problem {c.problem_no}: {c.title}")
    try:
        rec = await change_step.change(c.base, c.problem_no, c.diagnosis)
    except Exception as e:  # noqa: BLE001 - one change that can't be applied skips that problem, not the whole run
        print(f"{c.cand}: change failed: {str(e)[:200]}")
        return {"status": f"failed: {str(e)[:120]}", "cost_usd": 0}
    if rec.get("branch_id") and not c.stop.is_set():
        rec["holdout_cand"] = await _execute(rec, c.cand, holdout_base, repeats, pool_step.CANDIDATE + c.n, c.stop)
    return rec


async def _resume(c: Candidate, rec: dict, holdout_base: str, repeats: int) -> dict:
    _say(f"resume {c.cand}: the pending change on {rec['branch_name']}")
    rec["holdout_cand"] = await _execute(rec, c.cand, holdout_base, repeats, pool_step.CANDIDATE + c.n, c.stop)
    return rec


def _superseded(c: Candidate) -> None:
    """Done-callback of a flushed candidate: log it as superseded (it is never decided)."""
    if c.task.cancelled():
        return
    if c.task.exception() is not None:
        print(f"  {c.cand} (flushed) failed: {c.task.exception()}")
        return
    rec = c.task.result()
    if not rec.get("branch_name"):
        return
    entries = journal.load()
    for e in entries:
        for p in e.get("problems", []):  # only the status this candidate's change set
            if p.get("status") == f"testing on {rec['branch_name']}":
                p["status"] = f"superseded ({c.flushed_by} deployed first; this branch is on the old development)"
    journal.save(entries)
    journal.add({"id": f"flush-{c.cand}", "time": journal.stamp(), "kind": "flush", "label": c.cand,
                 "file": rec.get("file", "").replace(".json", ".md"), "branch_name": rec.get("branch_name"),
                 "summary": f"{c.cand} ({c.title}) superseded: {c.flushed_by} deployed first",
                 "result": "not decided · branch left · runs not started were skipped"})
    print(f"  {c.cand} flushed and logged as superseded")


def _flush(younger, winner: Candidate) -> None:
    """A deploy changed development: the younger candidates were branched from the old one."""
    for c in younger:
        c.stop.set()
        c.flushed_by = winner.cand
        c.task.add_done_callback(lambda _t, c=c: _superseded(c))
        _say(f"flush {c.cand} ({c.title}): branched from the development {winner.cand} just replaced")


async def _forwarded(rec: dict, cand: str, holdout_cand: str | None) -> str | None:
    """The winner's batch as the new baseline, if development now has exactly the branch's config."""
    if not FORWARD_BASELINE or (USE_HOLDOUT and not holdout_cand):
        return None
    try:
        async with hr.connect() as s:
            same = (await context.agent_config(s, hr.DEV_BRANCH_ID) == await context.agent_config(s, rec["branch_id"])
                    and await context.tool_configs(s, hr.DEV_BRANCH_ID) == await context.tool_configs(s, rec["branch_id"])
                    and await context.initial_message(s, hr.DEV_BRANCH_ID) == await context.initial_message(s, rec["branch_id"]))
    except Exception as e:  # noqa: BLE001 - can't compare: measure development instead
        print(f"forwarding check failed ({str(e)[:120]}): measure development")
        return None
    if not same:
        print("development differs from the deployed branch (a teammate's merge?): measure it")
        return None
    journal.add({"id": f"forward-{cand}", "time": journal.stamp(), "kind": "baseline", "label": cand,
                 "file": str(journal.runs_file(cand).relative_to(journal.REPO)),
                 "summary": f"baseline forwarded from {cand}: development has the same prompt, tools and initial message",
                 "result": "no re-measure"})
    return cand


async def _new_baseline(rec: dict, cand: str, holdout_cand: str | None, repeats: int) -> tuple[str, str]:
    fwd = await _forwarded(rec, cand, holdout_cand)
    if fwd:
        _say(f"baseline forwarded: `{fwd}` (same config as development now)")
        return fwd, holdout_cand or f"{fwd}-holdout"
    base = await _baseline(repeats)
    holdout_base = f"{base}-holdout"
    if USE_HOLDOUT and not _has_runs(holdout_base):
        _say(f"measure {holdout_base} on development-branch")
        await _measure(holdout_base, hr.DEV_BRANCH_ID, repeats, "H-")
    return base, holdout_base


async def loop(cycles: int, budget: float, repeats: int, do_ship: bool, base: str | None, arch: list[str] | None = None,
               depth: int = 2) -> None:
    spent = 0.0
    arch_deployed = False
    n = len([e for e in journal.load() if e["kind"] == "change"])  # continue numbering across restarts
    base = base or await _baseline(repeats)
    holdout_base = f"{base}-holdout"

    # Holdout baseline on development-branch (default; --no-holdout skips it).
    if USE_HOLDOUT:
        if not _has_runs(holdout_base):
            _say(f"measure {holdout_base} on development-branch")
            await _measure(holdout_base, hr.DEV_BRANCH_ID, repeats, "H-")
        if not _has_runs(holdout_base):
            print("WARNING: holdout on but no H- tests in HappyRobot yet. The gate will refuse to ship.")
    else:
        print("holdout off (--no-holdout): public tests only")

    if arch and not _late():
        import arch as arch_step
        _say(f"architecture search: {', '.join(arch)}")
        res = await arch_step.search(arch, base, repeats, do_ship, dry=False)
        spent += sum(r.get("cost_usd", 0) for r in res["ranked"])
        if res["deployed"]:
            arch_deployed = True
            base = res["deployed"]["base"]
            holdout_base = res["deployed"]["holdout"] or holdout_base
            _say(f"architecture {res['winner']['archetype']} deployed: baseline now `{base}`")

    inflight: deque[Candidate] = deque()
    flushed: list[Candidate] = []  # awaited before returning, so their started runs finish and get logged
    problems, problem_no, diag_file, issued, why = None, 0, None, 0, None
    deployed_any = bool(arch_deployed)
    if not _late():
        for rec in _pending_changes(base)[:max(cycles, 0)]:
            n += 1; issued += 1
            c = Candidate(n, rec.get("problem_no"), rec["problem"], base, rec.get("diagnosis"))
            c.task = asyncio.create_task(_resume(c, rec, holdout_base, repeats))
            inflight.append(c)

    try:
        while True:
            if _late():
                why = f"past {DEADLINE}: stop"; break
            # Issue: keep up to `depth` candidates in flight.
            while len(inflight) < depth and issued < cycles and spent < budget and not _late(FINAL_RESERVE if USE_FINAL else 0):
                if problems is None or problem_no >= len(problems):
                    if inflight:
                        break  # re-diagnose only after every candidate is decided: the diagnosis reads their outcome
                    _say(f"diagnose {base}")
                    d = await diagnose_step.diagnose(base, hr.DEV_BRANCH_ID)
                    spent += diagnose_step.LAST.get("cost_usd", 0)
                    diag_file = diagnose_step.LAST.get("file")
                    problems, problem_no = d.problems, 0
                    if not problems:
                        why = "no backed problem left: stop"; break
                problem_no += 1; n += 1; issued += 1
                c = Candidate(n, problem_no, problems[problem_no - 1].title, base, diag_file)
                c.task = asyncio.create_task(_prepare_and_execute(c, holdout_base, repeats))
                inflight.append(c)
                _say(f"cycle {n} issued ({len(inflight)} in flight): problem {problem_no}: {c.title}")
            if not inflight:
                why = why or (f"budget ${budget} reached (${spent:.2f}): stop" if spent >= budget else "cycles done"); break

            # Retire the oldest candidate, in issue order.
            c = inflight.popleft()
            rec = await c.task
            spent += rec.get("cost_usd", 0)
            if not rec.get("branch_id"):
                _say(f"{c.cand}: change not applied ({rec['status']}): next problem"); continue
            result, holdout_cand = await _retire(rec, c.cand, rec.get("holdout_cand"), base, holdout_base, repeats, do_ship)
            spent += result.get("judge_cost_usd", 0)
            print(f"spent so far: ${spent:.2f} · {pool_step.POOL.line()}")

            if result["outcome"] == "deployed":
                deployed_any = True
                # development-branch changed: younger candidates are stale, the next diagnosis starts from it.
                _flush(list(inflight), c)
                flushed += inflight
                inflight.clear()
                base, holdout_base = await _new_baseline(rec, c.cand, holdout_cand, repeats)
                problems = None
    finally:
        for c in inflight:  # stopped early (deadline or a crash): start no more runs
            c.stop.set()
            c.task.cancel()
    if flushed:
        _say(f"wait for {len(flushed)} flushed candidate(s) to finish the runs they started")
        done = await asyncio.gather(*(c.task for c in flushed), return_exceptions=True)
        spent += sum(r.get("cost_usd", 0) for r in done if isinstance(r, dict))
    if why:
        _say(why)
    if USE_FINAL and not deployed_any and not _late():
        await _final_check(base, do_ship)
    _say(f"loop done · spent ${spent:.2f} · baseline now `{base}` · {pool_step.POOL.line()}")

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cycles", type=int, default=3)
    p.add_argument("--budget", type=float, default=5.0, help="max API dollars for this run")
    p.add_argument("--repeats", type=int, default=2)
    p.add_argument("--base", default=None, help="force a baseline label; default: the batch measured at development's current commit (measured now if missing)")
    p.add_argument("--ship", action="store_true")
    p.add_argument("--arch", nargs="*", metavar="ARCHETYPE",
                   help="run an architecture search first; no names = all archetypes (see arch.py --list)")
    p.add_argument("--holdout", action="store_true", help="(default now) measure the H- holdout buyers and require them in the gate")
    p.add_argument("--no-holdout", action="store_true", help="public tests only: skip the holdout and its gate")
    p.add_argument("--no-training", action="store_true", help="don't measure the T- training buyers for the diagnosis")
    p.add_argument("--depth", type=int, default=2, help="candidates in flight at once (1 = the old sequential loop)")
    p.add_argument("--no-forward", action="store_true",
                   help="after a deploy, re-measure development instead of reusing the winner's batch as the baseline")
    p.add_argument("--no-precheck", action="store_true", help="skip Opus's pre-check of each change")
    p.add_argument("--no-final", action="store_true", help="skip the final check (ship the best measured candidate, then merges)")
    p.add_argument("--confirm", action="store_true", help="re-run each regressed buyer before counting it (off: count it from the batch)")
    a = p.parse_args()
    global USE_HOLDOUT, FORWARD_BASELINE, USE_TRAINING
    USE_HOLDOUT = not a.no_holdout
    USE_TRAINING = not a.no_training
    FORWARD_BASELINE = not a.no_forward
    change_step.USE_PRECHECK = not a.no_precheck
    global CONFIRM_REGRESSIONS
    CONFIRM_REGRESSIONS = a.confirm
    global USE_FINAL
    USE_FINAL = not a.no_final
    arch = None
    if a.arch is not None:
        import arch as arch_step
        arch = a.arch or sorted(arch_step.ARCHETYPES)
    asyncio.run(loop(a.cycles, a.budget, a.repeats, a.ship, a.base, arch, max(a.depth, 1)))


if __name__ == "__main__":
    main()
