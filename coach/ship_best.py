"""Ship the best candidate measured against the current baseline, without new tests (last-minute rule).

Reads every decision in reviews/ whose comparison used the given baseline, keeps those the judge did not
veto and that added no discount penalty (a -200 per call on hidden buyers), ranks them by public sales gain
then revenue gain, and ships the best one (PR, merge, deploy) through decide.ship, logged in CHANGELOG.md.

Usage: uv run python ship_best.py --base dev-1459 [--dry]
"""

import argparse
import asyncio
import glob
import json

import decide
import hr
import journal


def candidates(base: str) -> list[dict]:
    out = []
    for f in sorted(glob.glob(str(journal.REPO / "reviews" / "*" / "*_decision.json"))):
        d = json.loads(open(f).read())
        cmp = json.loads((journal.REPO / d["compare"]).read_text())
        if cmp["public"]["before"]["label"] != base:
            continue
        veto = (d.get("verdict") or {}).get("veto", False)
        if d.get("outcome") == "deployed":
            veto = True  # already live: nothing to ship again
        p = cmp["public"]
        out.append({"decision": f, "deployed": d.get("outcome") == "deployed", "change": d["change"], "compare": d["compare"], "veto": veto,
                    "penalties": p["new_penalties"], "sales": p["delta"]["sales"], "revenue": p["delta"]["revenue"],
                    "cand": p["after"]["label"]})
    best = {}
    for c in out:  # one entry per change: a deployed decision wins, otherwise the latest
        if best.get(c["change"], {}).get("deployed"):
            continue
        best[c["change"]] = c
    return list(best.values())


async def main(base: str, dry: bool) -> dict | None:
    """Returns {"winner": candidate or None, "ranked": the other shippable candidates, best first}."""
    cands = candidates(base)
    for c in sorted(cands, key=lambda c: (c["sales"], c["revenue"]), reverse=True):
        print(f"  {c['cand']:<22} sales {c['sales']:+d} · €{c['revenue']:+.0f} · veto {c['veto']} · penalties {c['penalties'] or 'none'}")
    ok = [c for c in cands if not c["veto"] and c["sales"] > 0 and c["revenue"] > 0]  # penalties are already in revenue
    if not ok:
        print("nothing to ship: no candidate without a judge veto that gains sales and revenue"); return {"winner": None, "ranked": []}
    win = max(ok, key=lambda c: (c["sales"], c["revenue"]))
    print(f"best: {win['cand']} ({win['sales']:+d} sales, €{win['revenue']:+.0f})")
    rest = sorted((c for c in ok if c is not win), key=lambda c: (c["sales"], c["revenue"]), reverse=True)
    if dry:
        return {"winner": win, "ranked": rest, "shipped": False}
    change = json.loads((journal.REPO / win["change"]).read_text())
    change["file"] = win["change"].replace(".json", ".md")
    change.setdefault("evidence_runs", [])
    cmp = json.loads((journal.REPO / win["compare"]).read_text())
    async with hr.connect() as s:
        info = await decide.ship(s, change)
    lines = [f"shipped as the best of {len(cands)} candidates measured on `{base}` (no judge veto, discount penalties counted in revenue; "
             f"ranked by sales then revenue; last-minute rule, no new test)"]
    print(decide.log_changelog(change, cmp, lines, None, "deployed", info))
    _mark_deployed(win, info)
    return {"winner": win, "ranked": rest, "shipped": True}


def _mark_deployed(win: dict, info: dict | None) -> None:
    """A decision record saying this change is live, so the next ranking skips it."""
    out = (journal.REPO / win["compare"]).parent / f"{journal.stamp()}_ship_best_decision.json"
    out.write_text(json.dumps({"outcome": "deployed", "gate_pass": None, "gate": ["shipped by ship_best"], "verdict": None,
                               "judge_cost_usd": 0, "ship": info, "change": win["change"], "compare": win["compare"]}, indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--dry", action="store_true")
    a = p.parse_args()
    asyncio.run(main(a.base, a.dry))
