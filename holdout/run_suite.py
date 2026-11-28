"""Launch one of our suites N times against a branch's working tree.

    set -a; . ./.env; set +a
    python3 holdout/run_suite.py holdout 3 noise              # development-branch
    BRANCH_ID=<id> python3 holdout/run_suite.py training 1 c1  # a coach branch

Writes runs/<HHMM>-<label>.json with every launched run id, per buyer.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from push_tests import BRANCH, HERE, call

ROOT = HERE.parent


def main():
    suite, repeats, label = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    ids = json.loads((HERE / "test_ids.json").read_text())[suite]
    launched = {buyer: [] for buyer in ids}
    for rep in range(repeats):
        for buyer, pid in ids.items():
            r = call("POST", f"/branches/{BRANCH}/e2e-scenarios/{pid}/run", {})
            launched[buyer].append(r["scenarioRunId"])
        print(f"round {rep + 1}/{repeats} launched")
        if rep + 1 < repeats:
            time.sleep(5)
    out = ROOT / "runs" / f"{datetime.now():%H%M}-{label}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(suite=suite, branch=BRANCH, repeats=repeats,
                                   launched_at=datetime.now().isoformat(timespec="seconds"),
                                   runs=launched), indent=2) + "\n")
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
