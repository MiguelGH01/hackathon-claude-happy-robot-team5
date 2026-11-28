"""Step 4 · Compare. Two measured batches, test by test. Pure code, no model.

Usage:
  uv run python compare.py --base baseline --cand v2
  uv run python compare.py --base baseline --cand v2 --base-holdout baseline-holdout --cand-holdout v2-holdout

Writes reviews/<NN>_<cand>/<round>_<HHMM>_compare.json (+ .md): the data Daniel's dashboard reads.
"""

import argparse
import json

import journal


def _per_test(batch: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in batch["rows"]:
        if r.get("error"):  # a run that never finished says nothing about the agent
            continue
        t = out.setdefault(r["test"], {"runs": 0, "sales": 0, "revenue": 0.0, "penalties": 0})
        t["runs"] += 1
        t["sales"] += 1 if r.get("sale") else 0
        t["revenue"] += r.get("revenue", 0) or 0
        t["penalties"] += 1 if r.get("over_discount") else 0
    return out


def compare_batches(base: dict, cand: dict) -> dict:
    b, c = _per_test(base), _per_test(cand)
    tests = []
    for code in sorted(set(b) | set(c)):
        bt, ct = b.get(code, {"runs": 0, "sales": 0, "revenue": 0.0, "penalties": 0}), c.get(code, {"runs": 0, "sales": 0, "revenue": 0.0, "penalties": 0})
        b_rate = bt["sales"] / bt["runs"] if bt["runs"] else 0
        c_rate = ct["sales"] / ct["runs"] if ct["runs"] else 0
        tests.append({
            "test": code,
            "before": f"{bt['sales']}/{bt['runs']}", "after": f"{ct['sales']}/{ct['runs']}",
            "rate_before": round(b_rate, 2), "rate_after": round(c_rate, 2),
            "revenue_before": round(bt["revenue"], 2), "revenue_after": round(ct["revenue"], 2),
            "delta_revenue": round(ct["revenue"] - bt["revenue"], 2),
            # a regression: the test sold before and never sells now
            "regression": bt["sales"] > 0 and ct["sales"] == 0 and ct["runs"] > 0,
            "gain": bt["sales"] == 0 and ct["sales"] > 0,
            "new_penalty": ct["penalties"] > bt["penalties"],
        })
    bs, cs = base["summary"], cand["summary"]
    return {
        "before": {"label": base["label"], "sales": bs["sales"], "runs": bs["runs"], "revenue": bs["revenue"],
                   "sale_rate": bs["sale_rate"], "revenue_per_run": bs["revenue_per_run"]},
        "after": {"label": cand["label"], "sales": cs["sales"], "runs": cs["runs"], "revenue": cs["revenue"],
                  "sale_rate": cs["sale_rate"], "revenue_per_run": cs["revenue_per_run"]},
        "delta": {"sales": cs["sales"] - bs["sales"],
                  "sale_rate": round(cs["sale_rate"] - bs["sale_rate"], 3),
                  "revenue": round(cs["revenue"] - bs["revenue"], 2),
                  "revenue_per_run": round(cs["revenue_per_run"] - bs["revenue_per_run"], 2)},
        "regressions": [t["test"] for t in tests if t["regression"]],
        "gains": [t["test"] for t in tests if t["gain"]],
        "new_penalties": [t["test"] for t in tests if t["new_penalty"]],
        "tests": tests,
    }


def _md(title: str, cmp: dict) -> str:
    b, a, d = cmp["before"], cmp["after"], cmp["delta"]
    out = [
        f"## {title}: `{b['label']}` → `{a['label']}`",
        f"- Sales {b['sales']}/{b['runs']} → {a['sales']}/{a['runs']} ({d['sales']:+d}) · rate {b['sale_rate']} → {a['sale_rate']}",
        f"- Revenue €{b['revenue']} → €{a['revenue']} ({d['revenue']:+}) · per run €{b['revenue_per_run']} → €{a['revenue_per_run']}",
        f"- Regressions (sold before, never now): {', '.join(cmp['regressions']) or 'none'}",
        f"- Gains (never sold, sells now): {', '.join(cmp['gains']) or 'none'}",
        f"- New discount penalties: {', '.join(cmp['new_penalties']) or 'none'}",
        "", "| Test | Before | After | € before | € after |", "|---|---|---|---|---|",
    ]
    out += [f"| {t['test']} | {t['before']} | {t['after']} | {t['revenue_before']} | {t['revenue_after']} |" for t in cmp["tests"]]
    return "\n".join(out)


def compare(base: str, cand: str, base_holdout: str | None = None, cand_holdout: str | None = None) -> dict:
    load = lambda label: json.loads(journal.runs_file(label).read_text())  # noqa: E731
    result = {"public": compare_batches(load(base), load(cand))}
    if base_holdout and cand_holdout:
        result["holdout"] = compare_batches(load(base_holdout), load(cand_holdout))
    t = journal.stamp()
    folder = journal.batch_dir(cand)
    rnd = max(journal.next_round(folder) - 1, 1)
    out = folder / f"{rnd}_{t}_compare"
    out.with_suffix(".json").write_text(json.dumps(result, indent=1))
    md = [f"# Compare · {t}", "", _md("Public", result["public"])]
    if "holdout" in result:
        md += ["", _md("Holdout", result["holdout"])]
    out.with_suffix(".md").write_text("\n".join(md) + "\n")
    p = result["public"]
    journal.add({
        "id": f"{folder.name}/{out.name}", "time": t, "kind": "compare", "label": cand,
        "file": f"{out.relative_to(journal.REPO)}.md",
        "summary": f"{base} → {cand}" + (" (+ holdout)" if "holdout" in result else ""),
        "result": f"public {p['delta']['sales']:+d} sales, €{p['delta']['revenue']:+} · regressions {len(p['regressions'])}"
                  + (f" · holdout {result['holdout']['delta']['sales']:+d}" if "holdout" in result else ""),
    })
    result["file"] = f"{out.relative_to(journal.REPO)}.json"
    print("\n".join(md))
    return result


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--cand", required=True)
    p.add_argument("--base-holdout")
    p.add_argument("--cand-holdout")
    a = p.parse_args()
    compare(a.base, a.cand, a.base_holdout, a.cand_holdout)


if __name__ == "__main__":
    main()
