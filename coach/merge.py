"""Coach step: merge a measured candidate into what is live, measure the merge, and let the gate decide.

Takes a candidate's change record (its prompt diff against the old development), applies that diff on top
of development's current prompt (another change may be live since), puts the result on a new branch,
measures it on the 20 public buyers, compares it with the live version's own batch, and calls decide
(gate + judge veto + ship). Nothing ships unless the merge passes the same rule as any change.

Usage: uv run python merge.py --change reviews/07_dev-1459/2_1516_change.json --live-batch c10 [--ship]
"""

import argparse
import asyncio
import json
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

import change as change_step
import compare as compare_step
import context
import decide
import hr
import journal
import measure as measure_step


def _apply_diff(text: str, diff: str) -> str | None:
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "prompt.md"
        f.write_text(text)
        p = subprocess.run(["patch", "--fuzz=3", "-s", str(f)], input=diff, text=True, capture_output=True)
        return f.read_text() if p.returncode == 0 else None


async def main(change_path: str, live_batch: str, ship: bool) -> dict | None:
    """Returns decide's record plus "label" (the merge's batch), or None when the diff doesn't apply."""
    rec = json.loads((journal.REPO / change_path).read_text())
    async with hr.connect() as s:
        name = f"merge-{datetime.now():%H%M%S}-{rec['branch_name'].removeprefix('coach-')[:24]}"
        summary = f"merge onto live: {rec['spec']['summary']}"
        if rec["spec"]["target"].startswith("tool"):  # a tool description is independent of the live prompt: apply it as is
            merged = None
            out = await change_step.apply_to_branch(s, name, summary,
                                                    tool_descriptions={rec["spec"]["tool_name"]: rec["spec"]["new_tool_description"]})
        else:
            live = (await context.agent_config(s, hr.DEV_BRANCH_ID))["prompt"]
            merged = _apply_diff(live, rec["diff"])
            if merged is None or merged == live:
                print("merge: the candidate's diff does not apply cleanly on the live prompt; nothing to do"); return
            out = await change_step.apply_to_branch(s, name, summary, prompt=merged)
    label = f"m{datetime.now():%H%M}"
    await measure_step.measure(label, out["branch_id"], 1, "P-", None, 20, branch_name=name)
    cmp = compare_step.compare(live_batch, label, None, None)
    new = {**rec, "branch_name": name, "branch_id": out["branch_id"], "commit": out.get("commit"),
           "spec": {**rec["spec"], **({"new_prompt": merged} if merged else {}), "summary": summary}, "status": "applied (merge)"}
    path = Path(cmp["file"]).parent / f"{journal.stamp()}_merge_change.json"
    (journal.REPO / path).write_text(json.dumps(new, indent=1))
    return {**await decide.decide(str(path), cmp["file"], ship), "label": label}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--change", required=True)
    p.add_argument("--live-batch", required=True, help="the live version's own batch label (its forwarded baseline)")
    p.add_argument("--ship", action="store_true")
    a = p.parse_args()
    asyncio.run(main(a.change, a.live_batch, a.ship))
