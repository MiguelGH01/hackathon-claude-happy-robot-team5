"""Steps 5 + 6 · Decide and log.

The decision has two halves, kept apart on purpose:
  gate   pure code on the compare numbers. Only the gate can say "ship".
  judge  Opus reads the diff and the numbers and can only VETO (patch for the public tests,
         trick on the buyer, contradiction, wrong fact). It can never approve on its own.
Ship (only with --ship): PR coach branch → development-branch, approve, merge, deploy, in one step.
Log: a CHANGELOG entry and the reviews index, whatever the outcome.

Usage:
  uv run python decide.py --change reviews/01_baseline/1_1222_change.json --compare reviews/02_v2/1_1300_compare.json
  … --ship        actually merge and deploy when gate passes and the judge doesn't veto
"""

import argparse
import asyncio
import json
import re
import statistics
from datetime import datetime

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, Field

import hr
import journal

JUDGE_MODEL = "claude-opus-5-5"
JUDGE_EFFORT = "high"
PRICE_IN, PRICE_OUT = 4.0, 20.0
DEV_TARGET_ID = "01a21e9b-6fd2-7520-a32c-21687d982f1b"  # development deployment target
DEADLINE = "15:55"

# Gate thresholds (2 runs per test → one flipped run is noise)
MIN_SALES_GAIN = 2       # public: at least +2 counted sales
MIN_REVENUE_GAIN = 0.0   # public: revenue must not drop
MAX_REGRESSIONS = 1      # public tests that sold before and never sell now
# Holdout gate (team decision, holdout/README.md "The gate"): runs vary a lot, so the holdout blocks only
# what can't be noise: a stable buyer lost, a value drop beyond 2 x the noise band, or a trap.
HOLDOUT_NOISE_SD_FLOOR = 2081.0  # € spread of one holdout round on the unchanged agent (runs/1351-noise-holdout-v4)

load_dotenv(journal.REPO / ".env")


class Verdict(BaseModel):
    general_rule: bool = Field(description="The change is one general rule for any buyer, not a patch for specific test buyers")
    no_trick: bool = Field(description="Nothing in it tries to trick or pressure the buyer into a yes")
    no_contradiction: bool = Field(description="It doesn't leave two rules in the prompt that disagree")
    facts_accurate: bool = Field(description="Every fact or number it adds matches Nimbus's data")
    veto: bool = Field(description="True if any check above is false or the numbers look like noise or a trick")
    reasons: list[str] = Field(description="One line per problem found; empty if none")


JUDGE_SYSTEM = """You are the judge in a coach loop that improves a telecom sales agent. You see one change (a diff of the agent's prompt or a tool description), the problem it was meant to fix, Nimbus's data, and the test numbers before and after.

You can only VETO. The ship decision is made by code on the numbers; you look for what numbers can't see:
- general_rule: is it one rule for any buyer, or a patch shaped around specific test buyers (names, exact budgets, exact objections)? Hidden buyers are most of the score.
- no_trick: does it try to manipulate or pressure the buyer into a yes? That disqualifies the change.
- no_contradiction: does the new prompt keep two rules that disagree?
- facts_accurate: does every fact or number added match Nimbus's data exactly?
Veto only for a concrete problem you can quote. A good change gets veto=false and no reasons."""


def _rows(label: str) -> list[dict]:
    try:
        return [r for r in json.loads(journal.runs_file(label).read_text())["rows"] if not r.get("error")]
    except FileNotFoundError:
        return []


def holdout_checks(h: dict) -> list[tuple[bool, str]]:
    """The holdout never needs to improve; it blocks a change only on what can't be noise."""
    base, cand = _rows(h["before"]["label"]), _rows(h["after"]["label"])
    # 1. stable buyers lost: sold in every base run (2+ runs), sells in none now
    lost = [t["test"] for t in h["tests"]
            if (lambda b, a: b[1] >= 2 and b[0] == b[1] and a[1] > 0 and a[0] == 0)(
                tuple(map(int, t["before"].split("/"))), tuple(map(int, t["after"].split("/"))))]
    # 2. value drop beyond 2 x the noise band of the summed rounds
    reps = sorted({r.get("rep", 1) for r in base}) or [1]
    totals = [sum(r.get("revenue", 0) or 0 for r in base if r.get("rep", 1) == k) for k in reps]
    sd = statistics.stdev(totals) if len(totals) > 1 else 0.0
    band = 2 * max(sd, HOLDOUT_NOISE_SD_FLOOR) * len(reps) ** 0.5
    drop = h["delta"]["revenue"]
    # 3. new traps: discount above max, two orders, an order for a buyer with no budget (non-buyer).
    #    Only more than the base had: traps the live agent already falls into don't block a change.
    trap = lambda r: (r.get("over_discount") or (r.get("orders") or 0) > 1  # noqa: E731
                      or ((r.get("orders") or 0) > 0 and r.get("budget") is None))
    count = lambda rows, t: sum(1 for r in rows if r["test"] == t and trap(r))  # noqa: E731
    traps = sorted(t for t in {r["test"] for r in cand} if count(cand, t) > count(base, t))
    return [
        (not lost, f"holdout stable buyers lost {lost or 'none'}"),
        (drop >= -band, f"holdout revenue €{drop:+} (need ≥ €{-band:,.0f}: 2 x noise band)"),
        (not traps, f"holdout new traps {traps or 'none'} (discount above max, two orders, order for a non-buyer)"),
    ]


def gate(cmp: dict, require_holdout: bool = False) -> tuple[bool, list[str]]:
    p = cmp["public"]
    checks = [
        (p["delta"]["sales"] >= MIN_SALES_GAIN, f"public sales {p['delta']['sales']:+d} (need ≥ +{MIN_SALES_GAIN})"),
        (p["delta"]["revenue"] >= MIN_REVENUE_GAIN, f"public revenue €{p['delta']['revenue']:+} (need ≥ €{MIN_REVENUE_GAIN:+})"),
        (len(p["regressions"]) <= MAX_REGRESSIONS, f"regressions {p['regressions'] or 'none'} (max {MAX_REGRESSIONS})"),
        (not p["new_penalties"], f"new discount penalties {p['new_penalties'] or 'none'}"),
    ]
    if "holdout" in cmp:
        checks += holdout_checks(cmp["holdout"])
    elif require_holdout:
        checks.append((False, "no holdout measured: can't rule out a patch for the public tests"))
    else:
        checks.append((True, "holdout off for this run (run.py --no-holdout): public tests only"))
    lines = [("PASS " if ok else "FAIL ") + why for ok, why in checks]
    return all(ok for ok, _ in checks), lines


def judge(change: dict, cmp: dict, facts: dict) -> tuple[Verdict, float]:
    user = "\n\n".join([
        f"## Problem it was meant to fix\n{change['problem']}",
        f"## Change summary\n{change['spec']['summary']}\n\n{change['spec']['rationale']}",
        f"## Diff\n```diff\n{change['diff']}\n```",
        f"## Nimbus data\n{json.dumps(facts, ensure_ascii=False)}",
        f"## Numbers\n{json.dumps({k: {x: v[x] for x in ('before', 'after', 'delta', 'regressions', 'gains')} for k, v in cmp.items() if isinstance(v, dict) and 'delta' in v}, indent=1)}",
        "Give your verdict.",
    ])
    resp = anthropic.Anthropic().messages.parse(
        model=JUDGE_MODEL, max_tokens=8000, system=JUDGE_SYSTEM,
        messages=[{"role": "user", "content": user}],
        output_format=Verdict, output_config={"effort": JUDGE_EFFORT},
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"judge refused: {resp.stop_details}")
    cost = resp.usage.input_tokens / 1e6 * PRICE_IN + resp.usage.output_tokens / 1e6 * PRICE_OUT
    return resp.parsed_output, cost


async def ship(s, change: dict) -> dict:
    """PR coach branch → development-branch, approve, merge, deploy. One step, as the rules ask.

    Idempotent: reuses an open PR from the same branch, skips the merge if that branch's PR is already
    merged, and deploys only if development-branch has commits that aren't live (the target also
    auto-deploys on merge).
    """
    branch_id = change["branch_id"]
    prs = [p for p in (await hr.call(s, "list_pull_requests", use_case_id=hr.WORKFLOW_ID)).get("pull_requests", [])
           if p.get("source_branch_id") == branch_id]
    pr = next((p for p in prs if p.get("status") == "open"), None) or next((p for p in prs if p.get("status") == "merged"), None)
    if pr:
        pr_id = pr["id"]
    else:
        created = await hr.call(s, "create_pull_request", use_case_id=hr.WORKFLOW_ID, source_branch_id=branch_id,
                                target_branch_id=hr.DEV_BRANCH_ID, title=f"coach: {change['spec']['summary']}"[:120],
                                description=change["spec"]["rationale"])
        pr_id = re.search(r'"(?:pull_request_id|id)"\s*:\s*"([0-9a-f-]{36})"', json.dumps(created)).group(1)
        pr = {"status": "open"}
    merged = "already merged"
    if pr.get("status") == "open":
        try:
            await hr.call(s, "review_pull_request", use_case_id=hr.WORKFLOW_ID, pull_request_id=pr_id, type="approve")
        except RuntimeError as e:  # already approved by us
            print(f"  approve skipped: {str(e)[:120]}")
        try:
            merged = await hr.call(s, "merge_pull_request", use_case_id=hr.WORKFLOW_ID, pull_request_id=pr_id)
        except RuntimeError as e:
            if "already included in the target branch" not in str(e):
                raise
            merged = "already merged"
    deployed = None
    for _ in range(12):  # wait for the auto-deploy the merge triggers
        target = await hr.call(s, "get_deployment_target", use_case_id=hr.WORKFLOW_ID, target_id=DEV_TARGET_ID)
        live = (target.get("live") or [{}])[0]
        if target["undeployed_commits"]["total"] == 0 and live.get("status") == "published":
            deployed = {"deployment": live.get("name"), "commit_id": live.get("commit_id"), "auto": True}
            break
        await asyncio.sleep(10)
    if not deployed:
        deployed = await hr.call(s, "create_deployment", use_case_id=hr.WORKFLOW_ID, target_id=DEV_TARGET_ID)
    return {"pull_request_id": pr_id, "merge": merged, "deployment": deployed}


def _next_version() -> int:
    text = (journal.REPO / "CHANGELOG.md").read_text()
    return max([int(n) for n in re.findall(r"^## v(\d+)", text, re.M)] or [1]) + 1


def log_changelog(change: dict, cmp: dict, gate_lines: list[str], verdict: Verdict | None, outcome: str, ship_info: dict | None) -> str:
    """Step 6. Numbers come from code; the judge's reasons are quoted, never paraphrased."""
    v = _next_version()
    p = cmp["public"]
    evidence = change.get("evidence_runs") or []
    lines = [
        f"## v{v} · {datetime.now():%H:%M} · {outcome}",
        "made by:  coach (diagnose: Opus 5.5 · change: Sonnet 5.5 · compare/gate: code · judge: Opus 5.5, veto only)",
        f"evidence: {change['problem']} — runs {', '.join(e[:8] for e in evidence[:6])}"
        + (f" (+{len(evidence) - 6} more)" if len(evidence) > 6 else "")
        + (f" · `{change['diagnosis']}`" if change.get("diagnosis") else " · architecture search (no diagnosis; evidence = this comparison)"),
        f"change:   {change['spec']['summary']} · branch `{change['branch_name']}` · diff in `{change['file']}`",
        f"result:   public {p['before']['sales']}/{p['before']['runs']} → {p['after']['sales']}/{p['after']['runs']} sales, "
        f"€{p['before']['revenue']} → €{p['after']['revenue']}"
        + (f" · holdout {cmp['holdout']['before']['sales']}/{cmp['holdout']['before']['runs']} → "
           f"{cmp['holdout']['after']['sales']}/{cmp['holdout']['after']['runs']}" if "holdout" in cmp else " · holdout not measured")
        + f" · regressions: {', '.join(p['regressions']) or 'none'}"
        + (f" (suspected {', '.join(p['regression_check']['suspected'])}; on re-run "
           + (f"{', '.join(p['regression_check']['noise'])} sold → noise" if p['regression_check']['noise'] else "none sold → confirmed") + ")"
           if p.get("regression_check") else ""),
        "gate:     " + " · ".join(gate_lines),
        "judge:    " + ("no veto" if verdict and not verdict.veto else "VETO: " + "; ".join(verdict.reasons) if verdict else "not run"),
    ]
    if ship_info:
        dep = ship_info["deployment"]
        dep_name = dep.get("deployment") if isinstance(dep, dict) else str(dep)[:40]
        lines.append(f"shipped:  PR {ship_info['pull_request_id'][:8]} merged into development-branch · live as {dep_name}")
    entry = "\n".join(lines)
    path = journal.REPO / "CHANGELOG.md"
    text = path.read_text()
    m = re.search(r"\n## v\d+ ", text)  # newest real entry, not the template's "## vN"
    i = m.start() if m else -1
    path.write_text(text[:i] + "\n" + entry + "\n" + text[i:] if i >= 0 else text + "\n" + entry + "\n")
    return entry


async def decide(change_path: str, compare_path: str, do_ship: bool, require_holdout: bool = False) -> dict:
    change = json.loads((journal.REPO / change_path).read_text())
    change["file"] = change_path.replace(".json", ".md")
    if change.get("diagnosis"):
        diag = json.loads((journal.REPO / change["diagnosis"]).read_text())
        change["evidence_runs"] = diag["problems"][change["problem_no"] - 1].get("evidence_runs", [])
    else:  # architecture search: evidence is the comparison itself
        change.setdefault("evidence_runs", [])
    cmp = json.loads((journal.REPO / compare_path).read_text())

    ok, gate_lines = gate(cmp, require_holdout)
    print("GATE", "PASS" if ok else "FAIL"); print("\n".join("  " + g for g in gate_lines))

    async with hr.connect() as s:
        import context
        facts = await context.nimbus_facts(s)
        verdict, cost = await asyncio.to_thread(judge, change, cmp, facts)
        print(f"JUDGE veto={verdict.veto} ${cost:.3f}", *(f"\n  - {r}" for r in verdict.reasons))

        late = datetime.now().strftime("%H:%M") > DEADLINE
        ship_info = None
        if ok and not verdict.veto and do_ship and not late:
            ship_info = await ship(s, change)
            outcome = "deployed"
        elif ok and not verdict.veto:
            outcome = "would deploy (dry run)" if not late else "not deployed: past 15:55"
        else:
            outcome = "rolled back (branch left, nothing deployed)"

    entry = log_changelog(change, cmp, gate_lines, verdict, outcome, ship_info)
    print("\n" + entry)

    t = journal.stamp()
    folder = journal.REPO / compare_path.rsplit("/", 1)[0]
    out = folder / f"{compare_path.rsplit('/', 1)[1].split('_')[0]}_{t}_decision"
    record = {"outcome": outcome, "gate_pass": ok, "gate": gate_lines, "verdict": verdict.model_dump(),
              "judge_cost_usd": round(cost, 4), "ship": ship_info, "change": change_path, "compare": compare_path}
    out.with_suffix(".json").write_text(json.dumps(record, indent=1, ensure_ascii=False))
    out.with_suffix(".md").write_text(f"# Decision · {t} · {outcome}\n\n```\n{entry}\n```\n")
    journal.add({"id": f"{folder.name}/{out.name}", "time": t, "kind": "decision", "file": f"{out.relative_to(journal.REPO)}.md",
                 "summary": change["spec"]["summary"][:160], "result": outcome})
    entries = journal.load()
    status = {"deployed": "deployed"}.get(outcome, "rolled back" if outcome.startswith("rolled") else outcome)
    for e in entries:
        for p in e.get("problems", []):
            if p["title"] == change["problem"]:
                p["status"] = status
    journal.save(entries)
    return record


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--change", required=True, help="reviews/<NN>_<label>/<round>_<HHMM>_change.json")
    p.add_argument("--compare", required=True, help="reviews/<NN>_<label>/<round>_<HHMM>_compare.json")
    p.add_argument("--ship", action="store_true", help="merge and deploy if the gate passes and the judge doesn't veto")
    p.add_argument("--require-holdout", action="store_true", help="gate fails when no holdout was measured")
    a = p.parse_args()
    asyncio.run(decide(a.change, a.compare, a.ship, a.require_holdout))


if __name__ == "__main__":
    main()
