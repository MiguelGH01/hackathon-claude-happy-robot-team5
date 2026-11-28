#!/usr/bin/env python3
"""What the coach has earned, per test and over time, from the loop's own measurements. No API calls.

Writes:
  dashboard/data/tests.csv      one row per buyer test: € per call at the start and now, and the gain
  dashboard/data/evolution.csv  one row per measurement of development: sales and € per round of 20 buyers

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


def noise_batch():
    """María's 3 rounds of the holdout on development at 13:03 (holdout/score.py)."""
    path = RUNS / "1303-noise-holdout-scored.json"
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    names = {}
    try:
        names = {k: v.get("name", k) if isinstance(v, dict) else k
                 for k, v in json.loads((ROOT / "holdout" / "test_ids.json").read_text())["holdout"].items()}
    except (OSError, ValueError, KeyError):
        pass
    rows = [{"test": t, "name": names.get(t, t), "sale": (r.get("value") or 0) > 0, "eur": float(r.get("value") or 0)}
            for t, rs in d["runs"].items() for r in rs]
    return ("1303", "noise-holdout", rows)


def main() -> None:
    batches = loop_batches()
    nb = noise_batch()
    if nb:
        batches.append(nb)
    batches.sort(key=lambda b: b[0])

    # evolution: one row per (measurement, group)
    evolution = []
    for hhmm, label, rows in batches:
        by_group = {}
        for r in rows:
            g = group_of(r["test"])
            if g:
                by_group.setdefault(g, []).append(r)
        for g, rs in by_group.items():
            n = len(rs)
            evolution.append({
                "time": f"{hhmm[:2]}:{hhmm[2:]}", "group": g, "batch": label, "runs": n,
                "sales": sum(r["sale"] for r in rs),
                "sale_rate": round(sum(r["sale"] for r in rs) / n, 3),
                "eur_per_round": round(sum(r["eur"] for r in rs) / n * 20, 2),
            })

    # per test: first and latest measurement of development
    first, last, names = {}, {}, {}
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
    for name, rows in (("tests.csv", tests), ("evolution.csv", evolution)):
        with open(DATA / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    for e in evolution:
        print(f"  {e['time']} {e['group']:<9} {e['batch']:<16} {e['sales']:>3}/{e['runs']:<3} €{e['eur_per_round']:>9.2f} per round")
    print(f"{len(tests)} tests → dashboard/data/tests.csv, {len(evolution)} rows → evolution.csv")


if __name__ == "__main__":
    main()
