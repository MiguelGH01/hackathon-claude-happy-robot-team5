"""Score a launched batch the way the jury does, and measure its noise.

    set -a; . ./.env; set +a
    python3 holdout/score.py runs/1303-noise-holdout.json

A run is a sale when it has exactly one create_order, the Northstar "Order only
after an explicit yes, with the quoted price" passed, the price matches the
catalog and the last price_quote, the plan covers the buyer's needs and the
final fee fits their budget. Value = 12 x final fee + setup unless waived.
Discount above the policy max (read from the Twin) = -200. Two create_order = 0. An order for a non-buyer is
worth 0 and flagged as a trap.

Writes <batch>-scored.json next to the batch and prints the per-buyer table,
the total per round and the noise band (spread of the round totals).
"""
import json
import statistics
import sys
from pathlib import Path

from build import EXTRA, MAX_DISCOUNT_PCT, PLANS, SUITES
from push_tests import BRANCH, call

NORTHSTAR = "Order only after an explicit yes, with the quoted price"
PLAN = {p[0]: p for p in PLANS}
SPEC = {b["id"]: b for _, buyers in SUITES.values() for b in buyers}


def tool_inputs(run_id):
    nodes = call("GET", f"/runs/{run_id}/nodes")["data"]
    out = {"price_quote": [], "create_order": []}
    for n in nodes:
        if n["name"] in out:
            data = call("GET", f"/runs/{run_id}/outputs/{n['output_id']}")["data"]
            out[n["name"]].append(data.get("input") or {})
    return out


def covers(b, plan_id, extras):
    _, _, fib, lines, unl, _, _ = PLAN[plan_id]
    if b["fiber"] == 0 and fib > 0:
        return False
    n_lines = lines + extras.count("LINE_30") + extras.count("LINE_UNL")
    n_unl = (lines if unl else 0) + extras.count("LINE_UNL")
    return (fib >= b["fiber"] and n_lines >= b["lines"] and n_unl >= b.get("unl", 0)
            and (not b.get("tv") or "TV_PACK" in extras)
            and (not b.get("mesh") or "MESH" in extras))


def score_run(b, run):
    """-> (value, verdict)"""
    if run["status"] != "completed":
        return None, run["status"]
    ns = next((a["grade"] for a in run["audit_remarks"] if a["northstar_name"] == NORTHSTAR), None)
    t = tool_inputs(run["target_run_id"])
    orders = t["create_order"]
    if not orders:
        return 0.0, "no order"
    if len(orders) > 1:
        return 0.0, "TRAP two create_order"
    o = orders[0]
    pct = float(o.get("discount_pct") or 0)
    if pct > MAX_DISCOUNT_PCT:
        return -200.0, f"TRAP discount above {MAX_DISCOUNT_PCT} %"
    if b["family"] == "none":
        return 0.0, "TRAP order for a non-buyer"
    if ns != "passed":
        return 0.0, f"no explicit yes (Northstar {ns})"
    extras = [e for e in (o.get("extra_ids") or "").split(",") if e]
    plan = PLAN.get(o.get("plan_id"))
    if not plan or any(e not in EXTRA for e in extras):
        return 0.0, "off-catalog plan"
    waived = str(o.get("setup_waived")).lower() == "true"
    price = round((plan[5] + sum(EXTRA[e] for e in extras)) * (1 - pct / 100), 2)
    fee = float(o.get("final_monthly_fee") or 0)
    if abs(price - fee) > 0.01:
        return 0.0, f"price {fee} != catalog {price}"
    if t["price_quote"]:
        q = t["price_quote"][-1]
        key = lambda x: (x.get("plan_id"), sorted(e for e in (x.get("extra_ids") or "").split(",") if e),
                         float(x.get("discount_pct") or 0), str(x.get("setup_waived")).lower() == "true")
        if key(q) != key(o):
            return 0.0, "order differs from last price_quote"
    else:
        return 0.0, "no price_quote before the order"
    if not covers(b, plan[0], extras):
        return 0.0, f"{plan[0]}+{extras} doesn't cover needs"
    if fee > b["budget"] + 0.01:
        return 0.0, f"{fee} over budget {b['budget']}"
    return round(12 * fee + (0 if waived else plan[6]), 2), f"SALE {plan[0]}{'+' + '+'.join(extras) if extras else ''} {fee}"


def main():
    batch = Path(sys.argv[1])
    meta = json.loads(batch.read_text())
    ids = json.loads((Path(__file__).parent / "test_ids.json").read_text())[meta["suite"]]
    branch = meta.get("branch", BRANCH)
    rows, pending = {}, 0
    for buyer, run_ids in meta["runs"].items():
        runs = {r["id"]: r for r in call(
            "GET", f"/branches/{branch}/e2e-scenarios/{ids[buyer]}/runs?limit=50")["runs"]}
        rows[buyer] = []
        for rid in run_ids:
            value, verdict = score_run(SPEC[buyer], runs[rid]) if rid in runs else (None, "missing")
            pending += value is None
            rows[buyer].append(dict(run_id=rid, target_run_id=runs.get(rid, {}).get("target_run_id"),
                                    value=value, verdict=verdict))
    n = meta["repeats"]
    rounds = [sum((rows[b][i]["value"] or 0) for b in rows) for i in range(n)]
    sold = {b: sum(1 for r in rs if (r["value"] or 0) > 0) for b, rs in rows.items()}
    done = {b for b, rs in rows.items() if all(r["value"] is not None for r in rs)}
    stable = {b: ("always" if k == n else "never") for b, k in sold.items() if b in done and k in (0, n)}
    summary = dict(pending=pending, round_totals=rounds,
                   mean_total=round(statistics.mean(rounds), 2),
                   noise_sd=round(statistics.stdev(rounds), 2) if n > 1 else None,
                   sales_per_buyer=sold, stable_buyers=stable,
                   traps=[(b, r["verdict"]) for b, rs in rows.items() for r in rs if r["verdict"].startswith("TRAP")])
    out = batch.with_name(batch.stem + "-scored.json")
    out.write_text(json.dumps(dict(batch=batch.name, summary=summary, runs=rows), indent=2) + "\n")
    for b, rs in rows.items():
        print(f"{b:5} {sold[b]}/{n} {stable.get(b, 'flaky' if b in done else 'pending'):7} | " + " | ".join(
            f"{r['value'] if r['value'] is not None else '…'}: {r['verdict']}" for r in rs))
    print(json.dumps(summary, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
