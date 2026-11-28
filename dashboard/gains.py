#!/usr/bin/env python3
"""What the coach has earned, per test and over time, from the loop's own measurements. No API calls.

Writes:
  dashboard/data/tests.csv      one row per buyer test: € per call at the start and now, and the gain
  dashboard/data/evolution.csv  one row per measurement of development (ours and the hackathon scorer's zz)
  dashboard/data/versions.csv   per agent version and group of buyers: share sold and € per round

Groups: public (P-, the 20 the organizers gave us), holdout (H-) and training (T-), María's own buyers.
Money is the hackathon's value: 12 x monthly fee + setup fee due, per sale (coach/measure.py scoring;
María's holdout scoring for the 13:03 noise run). "Per round" = average € per call x 20 buyers, so
batches with different repeat counts compare.

Usage: python3 dashboard/gains.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
DATA = ROOT / "dashboard" / "data"
DEV = "01a21e9b-6fcf-79ca-ae62-ea888eb2941f"
GROUPS = {"P-": "public", "H-": "holdout", "T-": "training"}
# Agent version live on development at a given local time (CHANGELOG): v4 deployed at 13:17.
VERSIONS = [("00:00", "v1 · starting agent"), ("13:17", "v4 · needs-matching (coach c3)"),
            ("14:59", "v6 · answers before the close (coach c4)"), ("15:52", "v20 · reply in the buyer's language (coach c10)")]


def version_at(hhmm: str) -> str:
    return [v for t, v in VERSIONS if hhmm >= t][-1]


def group_of(test: str) -> str | None:
    return next((g for p, g in GROUPS.items() if test.startswith(p)), None)


def loop_batches():
    """Measurements of development made by coach/measure.py: (time, label, rows)."""
    out = []
    for path in sorted(RUNS.glob("[0-9][0-9][0-9][0-9]-*.json")):
        d = json.loads(path.read_text())
        if not isinstance(d, dict) or d.get("branch_id") != DEV or not d.get("rows") or "-confirm" in d.get("label", ""):
            continue
        rows = [{"test": r["test"], "name": r.get("test_name", r["test"]), "sale": bool(r.get("sale")),
                 "eur": float(r.get("revenue") or 0)} for r in d["rows"] if not r.get("error")]
        out.append((path.stem[:4], d.get("label", path.stem[5:]), rows))
    return out


def noise_batches():
    """María's holdout rounds on development (holdout/score.py): runs/<HHMM>-noise-holdout*-scored.json."""
    names = {}
    out = []
    for path in sorted(RUNS.glob("[0-9][0-9][0-9][0-9]-noise-holdout*-scored.json")):
        d = json.loads(path.read_text())
        rows = [{"test": t, "name": names.get(t, t), "sale": (r.get("value") or 0) > 0, "eur": float(r.get("value") or 0)}
                for t, rs in d["runs"].items() for r in rs if r.get("value") is not None or r.get("verdict")]
        out.append((path.stem[:4], path.stem[5:].replace("-scored", ""), rows))
    return out


def main() -> None:
    batches = loop_batches()
    batches += noise_batches()
    batches.sort(key=lambda b: b[0])

    # evolution: one row per (measurement, group)
    evolution, names = [], {}
    for hhmm, label, rows in batches:
        by_group = {}
        for r in rows:
            g = group_of(r["test"])
            # trends compare the same buyers: leave out the BlueWave buyers added at 13:45 (numbers above 20)
            if g and int(r["test"].split("-")[1]) <= 20:
                by_group.setdefault(g, []).append(r)
        for g, rs in by_group.items():
            n = len(rs)
            t = f"{hhmm[:2]}:{hhmm[2:]}"
            evolution.append({
                "time": t, "group": g, "source": "team", "version": version_at(t), "batch": label, "runs": n,
                "sales": sum(r["sale"] for r in rs),
                "sale_rate": round(sum(r["sale"] for r in rs) / n, 3),
                "eur_per_round": round(sum(r["eur"] for r in rs) / n * 20, 2),
            })

    # the hackathon's own scorer runs (zz-scorer-* branches), scored by dashboard/scorer.py
    scorer_path = DATA / "scorer.json"
    if scorer_path.exists():
        for b in json.loads(scorer_path.read_text())["batches"]:
            rs = [r for r in b["rows"] if r["test"].startswith("P-")]
            if not rs or not b["time"]:
                continue
            n = len(rs)
            evolution.append({
                "time": b["time"], "group": "scorer", "source": "hackathon", "version": b["agent_version"],
                "batch": b["branch"], "runs": n, "sales": sum(r["sale"] for r in rs),
                "sale_rate": round(sum(r["sale"] for r in rs) / n, 3),
                "eur_per_round": round(sum(r["revenue"] for r in rs) / n * 20, 2),
            })
    evolution.sort(key=lambda e: (e["time"], e["group"]))

    # per version and group: runs-weighted average over the measurements of that version
    versions = []
    for (ver, g), es in sorted({(e["version"], e["group"]): None for e in evolution}.items()):
        es = [e for e in evolution if e["version"] == ver and e["group"] == g]
        runs = sum(e["runs"] for e in es)
        versions.append({
            "version": ver, "group": g, "measurements": len(es), "runs": runs,
            "sale_rate": round(sum(e["sale_rate"] * e["runs"] for e in es) / runs, 3),
            "eur_per_round": round(sum(e["eur_per_round"] * e["runs"] for e in es) / runs, 2),
            "first": min(e["time"] for e in es), "last": max(e["time"] for e in es),
        })

    # per test and agent version: every call of that version (our measurements + the scorer's zz runs)
    calls = {}
    for hhmm, label, rows in batches:
        ver = version_at(f"{hhmm[:2]}:{hhmm[2:]}")
        for r in rows:
            calls.setdefault((r["test"], ver), []).append(r)
            names.setdefault(r["test"], r["name"])
    if scorer_path.exists():
        for b in json.loads(scorer_path.read_text())["batches"]:
            for r in b["rows"]:
                calls.setdefault((r["test"], b["agent_version"]), []).append({"sale": bool(r.get("sale")), "eur": float(r.get("revenue") or 0)})
    by_version = []
    for (t, ver), rs in sorted(calls.items()):
        g = group_of(t)
        if g not in ("public", "training"):
            continue
        n = len(rs)
        by_version.append({
            "group": g, "test": t, "name": names.get(t, t).split(" ", 1)[1] if " " in names.get(t, t) else names.get(t, t),
            "version": ver, "calls": n, "sold": sum(r["sale"] for r in rs),
            "eur_total": round(sum(r["eur"] for r in rs), 2), "eur_per_call": round(sum(r["eur"] for r in rs) / n, 2),
        })

    # per test: first and latest measurement of development
    first, last = {}, {}
    for hhmm, label, rows in batches:
        per = {}
        for r in rows:
            per.setdefault(r["test"], []).append(r)
            names[r["test"]] = r["name"]
        for t, rs in per.items():
            v = {"eur": sum(r["eur"] for r in rs) / len(rs), "rate": sum(r["sale"] for r in rs) / len(rs),
                 "runs": len(rs), "at": f"{hhmm[:2]}:{hhmm[2:]}"}
            first.setdefault(t, v)
            last[t] = v
    tests = []
    for t in sorted(last, key=lambda t: (list(GROUPS.values()).index(group_of(t) or "public"), t)):
        g = group_of(t)
        if not g:
            continue
        f, l = first[t], last[t]
        same = f is l
        tests.append({
            "group": g, "test": t, "name": names[t].split(" ", 1)[1] if " " in names[t] else names[t],
            "start_eur_per_call": None if same else round(f["eur"], 2),
            "now_eur_per_call": round(l["eur"], 2),
            "gain_eur_per_call": None if same else round(l["eur"] - f["eur"], 2),
            "start_sale_rate": None if same else round(f["rate"], 2),
            "now_sale_rate": round(l["rate"], 2),
            "start_at": None if same else f["at"], "now_at": l["at"],
        })

    DATA.mkdir(parents=True, exist_ok=True)
    for name, rows in (("tests.csv", tests), ("evolution.csv", evolution), ("versions.csv", versions), ("by_version.csv", by_version)):
        with open(DATA / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    for e in evolution:
        print(f"  {e['time']} {e['group']:<9} {e['batch']:<16} {e['sales']:>3}/{e['runs']:<3} €{e['eur_per_round']:>9.2f} per round")
    for v in versions:
        print(f"  {v['version']:<32} {v['group']:<9} {v['measurements']} meas · {v['runs']:>3} calls · {v['sale_rate']:.0%} sold · €{v['eur_per_round']:>9.2f}/round")
    print(f"{len(tests)} tests → tests.csv, {len(evolution)} rows → evolution.csv, {len(versions)} rows → versions.csv")


if __name__ == "__main__":
    main()
