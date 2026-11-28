"""Create the training and holdout buyers as adversarial tests on a branch.

Same settings as the 20 public tests (whole_run, development, gpt-5.6-luna,
14 messages, 600 s). Skips a buyer whose test name already exists on the
branch, so it is safe to rerun. Writes holdout/test_ids.json.

    set -a; . ./.env; set +a; python3 holdout/push_tests.py
"""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
API = "https://platform.eu.happyrobot.ai/api/v2"
WORKFLOW = "01a21e9b-6fc9-76bc-be17-821d640073b0"
AGENT_NODE = "01a21e9b-6ff3-7995-b6d1-e845a231f315"
TRIGGER_SEED = "01a21e9b-6ff3-7995-b6d1-e84841a333e2"
BRANCH = os.environ.get("BRANCH_ID", "01a21e9b-6fcf-79ca-ae62-ea888eb2941f")  # development-branch


def call(method, path, body=None):
    req = urllib.request.Request(
        API + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {os.environ['HAPPYROBOT_API_KEY']}",
                 "Content-Type": "application/json"})
    for attempt in range(8):  # back off on rate limits (429) and transient 5xx
        try:
            with urllib.request.urlopen(req) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 7:
                raise
            time.sleep(min(30, 2 ** attempt))


def main():
    buyers = json.loads((HERE / "buyers.json").read_text())
    existing = {s["name"]: s["persistent_id"]
                for s in call("GET", f"/branches/{BRANCH}/e2e-scenarios")["scenarios"]}
    ids = {}
    for suite, items in buyers.items():
        ids[suite] = {}
        for o in items:
            if o["name"] in existing:
                ids[suite][o["id"]] = existing[o["name"]]
                continue
            body = dict(
                targetAgentNodePersistentId=AGENT_NODE, mode="whole_run",
                seeds=[dict(persistent_id=TRIGGER_SEED, kind="trigger", input={}, data={})],
                targetEnvironment="development", name=o["name"],
                description=f"{suite.capitalize()} buyer {o['id']}. Spec: holdout/build.py.",
                adversarialPrompt=o["adversarial_prompt"], adversarialModel="gpt-5.6-luna",
                openingMessage=o["opening_message"], maxAdversaryMessages=14,
                timeoutSeconds=600, gradingScope={"mode": "all"})
            s = call("POST", f"/branches/{BRANCH}/e2e-scenarios", body)["scenario"]
            ids[suite][o["id"]] = s["persistent_id"]
            print("created", o["id"], s["persistent_id"])
    (HERE / "test_ids.json").write_text(json.dumps(ids, indent=2) + "\n")
    print({k: len(v) for k, v in ids.items()})


if __name__ == "__main__":
    main()
