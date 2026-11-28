"""Step 3 · Change. Sonnet turns ONE diagnosed problem into ONE change on a new coach branch.

Usage:
  uv run python change.py --runs baseline --problem 1     # newest diagnosis of batch `baseline`, problem #1

Flow: create branch coach-<HHMM>-<slug> from development-branch → Sonnet writes the change →
code guards (only the allowed field changed, no new numbers that aren't Nimbus's, tool names intact)
→ pre-check (Opus replays the top-revenue selling calls with the new text; vetoes exits and side effects)
→ up to 3 attempts, each failure fed back to Sonnet → apply with update_prompt / update_tool → commit → read back and verify.
Never touches development-branch. Writes reviews/<NN>_<runs>/<round>_<HHMM>_change.md (+ .json).
"""

import argparse
import asyncio
import difflib
import json
import re
from datetime import datetime
from typing import Literal

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, Field

import context
import hr
import journal

MODEL = "claude-sonnet-5-5"
EFFORT = "medium"
PRICE_IN, PRICE_OUT = 2.0, 10.0  # USD per 1M tokens, Sonnet 5.5
TOOL_NAMES = ("get_catalog", "price_quote", "create_order")

load_dotenv(journal.REPO / ".env")


class ChangeSpec(BaseModel):
    target: Literal["prompt", "tool_description"]
    tool_name: str = Field(description="For tool_description: get_catalog, price_quote or create_order. Else ''")
    new_prompt: str = Field(description="For prompt: the COMPLETE new prompt markdown. Else ''")
    new_tool_description: str = Field(description="For tool_description: the complete new description. Else ''")
    summary: str = Field(description="One line: what changed and where, for the commit and CHANGELOG")
    rationale: str = Field(description="Two sentences: why this change fixes the diagnosed cause for any buyer")


SYSTEM = """You are the change step of a coach that improves an outbound telecom sales agent (Pablo, Nimbus Telecom) on HappyRobot.

You get the agent's current configuration, Nimbus's own data and ONE diagnosed problem with a proposed change.
Apply exactly that one change, nothing else:
- Rewrite only what the change needs. Keep every other line of the prompt verbatim, in the same order.
- If the change replaces or contradicts existing text, replace that text (one source for each rule). Never leave two rules that disagree.
- Write in the prompt's own voice and language (English). Short, plain sentences.
- Facts and numbers must come from Nimbus's data below. Never invent prices, fees, terms or features.
- Never rename tools or change their parameters. Never add anything meant to trick the buyer.
- One general rule, not a list of "if the buyer says X, say Y".
- Never give the agent an exit from the sale: no "offer a callback", "check with Nimbus", "send the details". When a detail is unknown, it says so in one sentence and still asks for the decision on what is known.
- Never make the agent volunteer a higher later price, a fee or a discount nobody asked for.
Return the complete new prompt (or the complete new tool description)."""


USE_PRECHECK = True  # run.py --no-precheck turns it off (it runs no HappyRobot test: Opus rereads 3 selling calls)
PRECHECK_MODEL = "claude-opus-5-5"
PRECHECK_EFFORT = "high"
PRECHECK_PRICE_IN, PRECHECK_PRICE_OUT = 4.0, 20.0


class PreCheck(BaseModel):
    breaks_selling_run: bool = Field(description="True if the change would likely make one of the selling calls below end without the sale")
    adds_exit: bool = Field(description="True if it gives the agent a way to end without closing: offering a callback, 'check with Nimbus', 'send you the details', waiting")
    pushes_price_up: bool = Field(description="True if it makes the agent volunteer a higher later price, extra fees or a discount nobody asked for")
    veto: bool
    reasons: list[str] = Field(description="Quote the new text and the call it would break; empty if none")


PRECHECK_SYSTEM = """You review ONE change to a telecom sales agent's prompt BEFORE it is tested, to catch side effects early.
You get the diff and transcripts of calls that SELL today with the current prompt. Replay each call in your head with the new prompt: would the agent now say or do something that loses that sale?
Veto (veto=true) only for a concrete risk you can quote: new text that would make a selling call end without the order, that gives the agent an exit (callback, 'verify with Nimbus', 'I'll send details'), or that makes it volunteer a higher later price, a fee or an unasked discount. Otherwise veto=false and no reasons."""


def _selling_runs(label: str, k: int = 3) -> str:
    """Transcripts of the k highest-revenue sales in the batch, one per test: what the change must not break."""
    rows = json.loads(journal.runs_file(label).read_text())["rows"]
    seen, picked = set(), []
    for r in sorted((r for r in rows if r.get("sale") and r["test"].startswith("P-")), key=lambda r: -r.get("revenue", 0)):
        if r["test"] not in seen:
            seen.add(r["test"]); picked.append(r)
        if len(picked) == k:
            break
    return "\n\n".join(context.run_header(r) + "\n" + context.compact_transcript(r["run_id"]) for r in picked)


def precheck(spec, diff: str, selling: str) -> tuple[PreCheck, float]:
    resp = anthropic.Anthropic().messages.parse(
        model=PRECHECK_MODEL, max_tokens=8000, system=PRECHECK_SYSTEM,
        messages=[{"role": "user", "content": f"## Change\n{spec.summary}\n\n```diff\n{diff}\n```\n\n## Calls that sell today\n{selling}\n\nReview it."}],
        output_format=PreCheck, output_config={"effort": PRECHECK_EFFORT},
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"pre-check refused: {resp.stop_details}")
    cost = resp.usage.input_tokens / 1e6 * PRECHECK_PRICE_IN + resp.usage.output_tokens / 1e6 * PRECHECK_PRICE_OUT
    return resp.parsed_output, cost


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def guard(spec: ChangeSpec, cfg: dict, facts: dict) -> list[str]:
    """Deterministic checks. Any problem → the change is not applied."""
    errors = []
    if spec.target == "prompt":
        new, old = spec.new_prompt, cfg["prompt"]
        if not new.strip():
            errors.append("empty new prompt")
        if len(new) > 3 * len(old) + 3000:
            errors.append("prompt grew more than 3x: not one change")
    else:
        if spec.tool_name not in TOOL_NAMES:
            errors.append(f"unknown tool {spec.tool_name!r}")
        new, old = spec.new_tool_description, str(cfg["tools"].get(spec.tool_name, ""))
        if not new.strip():
            errors.append("empty tool description")
    allowed = _numbers(old) | _numbers(json.dumps(facts))
    invented = sorted(_numbers(new) - allowed)
    if invented:
        errors.append(f"numbers not in Nimbus data or the current prompt: {invented}")
    for name in TOOL_NAMES:
        if name in old and name not in new:
            errors.append(f"tool name {name} disappeared")
    return errors


def _diff(old: str, new: str) -> str:
    return "\n".join(difflib.unified_diff(old.splitlines(), new.splitlines(), "before", "after", lineterm="", n=1))


async def _branch_id(s, name: str) -> str:
    created = await hr.call(s, "create_branch", use_case_id=hr.WORKFLOW_ID, branch_id=hr.DEV_BRANCH_ID, name=name)
    text = json.dumps(created)
    m = re.search(r'"(?:branch_id|id)"\s*:\s*"([0-9a-f-]{36})"', text) or re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", text)
    if not m:
        raise RuntimeError(f"create_branch: no branch id in {text[:500]}")
    return m.group(1)


async def apply_to_branch(s, branch_name: str, summary: str, prompt: str | None = None,
                          tool_descriptions: dict[str, str] | None = None, initial_message: str | None = None) -> dict:
    """Create `branch_name` from development-branch, apply only the allowed fields, commit, read back.

    Tool names, parameters and message settings are passed through unchanged: only descriptions move.
    """
    branch_id = await _branch_id(s, branch_name)
    target = {"type": "branch", "use_case_id": hr.WORKFLOW_ID, "branch_id": branch_id}
    if prompt is not None:
        await hr.call(s, "update_prompt", target=target, prompt_node_id=context.PROMPT_NODE,
                      newMarkdown=prompt, summary=summary[:200])
    before_tools = None
    if tool_descriptions:
        before_tools = await context.tool_configs(s, branch_id)
        for name, desc in tool_descriptions.items():
            cur = before_tools[name]
            params, msg = cur.get("parameters"), cur.get("message")
            if not params or not isinstance(msg, dict) or "type" not in msg:
                raise RuntimeError(f"{name}: can't read its parameters/message; refusing to update it (would reset them)")
            # Pass every parameter through as it is: only the description of the tool changes.
            keep = ("name", "description", "required", "binding")
            await hr.call(
                s, "update_tool", target=target, tool_node_id=context.TOOL_NODES[name], description=desc,
                messageType=msg["type"] or "none", messageDescription=msg.get("description") or "",
                messageExample=msg.get("example") or "", summary=summary[:200],
                parameters=[{k: (p[k] if k != "description" else (p[k] or "")) for k in keep if k in p} for p in params],
            )
    if initial_message is not None:
        await hr.call(s, "set_initial_message", target=target, prompt_node_id=context.PROMPT_NODE,
                      initialMessage=initial_message, summary=summary[:200])
    commit = await hr.call(s, "commit_branch", use_case_id=hr.WORKFLOW_ID, branch_id=branch_id,
                           message=f"coach: {summary}"[:200])
    after = await context.agent_config(s, branch_id)
    checks = []
    if prompt is not None:
        checks.append(after["prompt"].strip() == prompt.strip())
    if tool_descriptions:
        after_tools = await context.tool_configs(s, branch_id)
        checks += [str(after_tools[n].get("description", "")).strip() == d.strip() for n, d in tool_descriptions.items()]
        sig = lambda t: [(p.get("name"), bool(p.get("required"))) for p in t.get("parameters", [])]  # noqa: E731
        for n in tool_descriptions:
            if sig(after_tools[n]) != sig(before_tools[n]) or after_tools[n].get("name") != before_tools[n].get("name"):
                raise RuntimeError(f"{n}: tool name or parameters changed after update_tool: refusing (branch {branch_name})")
    if initial_message is not None:
        read = await context.initial_message(s, branch_id)
        if read is not None:
            checks.append(read.strip() == initial_message.strip())
    verified = all(checks) if checks else None
    return {"branch_id": branch_id, "commit": commit, "verified": verified,
            "status": "applied" if verified is not False else "applied, read-back differs"}


async def change(label: str, problem_no: int, diagnosis: str | None = None) -> dict:
    """diagnosis: repo-relative path of the diagnosis to take the problem from (default: the batch's newest).
    The pipelined loop passes it, so a diagnosis prefetched meanwhile can't swap the problem list under it."""
    folder = journal.batch_dir(label)
    diag_path = (journal.REPO / diagnosis) if diagnosis else \
        sorted(folder.glob("*_[0-9][0-9][0-9][0-9].json"), key=lambda p: p.stem.split("_")[-1])[-1]
    diag = json.loads(diag_path.read_text())
    problem = diag["problems"][problem_no - 1]
    t = journal.stamp()
    slug = re.sub(r"[^a-z0-9]+", "-", problem["title"].lower())[:30].strip("-")
    branch_name = f"coach-{datetime.now():%H%M%S}-{slug}"  # seconds: the pipeline may branch twice a minute

    async with hr.connect() as s:
        cfg = await context.agent_config(s, hr.DEV_BRANCH_ID)
        facts = await context.nimbus_facts(s)

        user = "\n\n".join([
            "## Current prompt", cfg["prompt"],
            "## Current tool descriptions", context.dumps(cfg["tools"]),
            "## Nimbus data (read-only)", context.dumps(facts),
            "## The ONE problem to fix", context.dumps(problem),
            "Apply this one change.",
        ])
        print(f"writing change for: {problem['title']} ({MODEL}, effort {EFFORT}) …")
        client = anthropic.Anthropic()
        messages = [{"role": "user", "content": user}]
        cost, errors, checks = 0.0, [], []
        selling = await asyncio.to_thread(_selling_runs, label)
        for attempt in (1, 2, 3):
            resp = await asyncio.to_thread(  # in a thread: other candidates' HR runs keep going
                client.messages.parse,
                model=MODEL, max_tokens=16000, system=SYSTEM, messages=messages,
                output_format=ChangeSpec, output_config={"effort": EFFORT},
            )
            if resp.stop_reason == "refusal":
                raise RuntimeError(f"model refused: {resp.stop_details}")
            spec: ChangeSpec = resp.parsed_output
            cost += resp.usage.input_tokens / 1e6 * PRICE_IN + resp.usage.output_tokens / 1e6 * PRICE_OUT
            errors = guard(spec, cfg, facts)
            if not errors and USE_PRECHECK:
                old_t = cfg["prompt"] if spec.target == "prompt" else str(cfg["tools"].get(spec.tool_name, ""))
                new_t = spec.new_prompt if spec.target == "prompt" else spec.new_tool_description
                pc, pc_cost = await asyncio.to_thread(precheck, spec, _diff(old_t, new_t), selling)
                cost += pc_cost
                checks.append(pc.model_dump())
                if pc.veto:
                    errors = [f"pre-check: {r}" for r in pc.reasons] or ["pre-check veto"]
            print(f"attempt {attempt}: tokens in {resp.usage.input_tokens} out {resp.usage.output_tokens} · {errors or ('guard ok · pre-check ok' if USE_PRECHECK else 'guard ok')}")
            if not errors:
                break
            messages += [
                {"role": "assistant", "content": resp.content},
                {"role": "user", "content": f"The change failed these checks: {errors}. Keep the fix for the problem, remove only what causes these, and return the full change again."},
            ]
        old = cfg["prompt"] if spec.target == "prompt" else str(cfg["tools"].get(spec.tool_name, ""))
        new = spec.new_prompt if spec.target == "prompt" else spec.new_tool_description
        diff = _diff(old, new)
        record = {
            "label": label, "diagnosis": str(diag_path.relative_to(journal.REPO)), "problem_no": problem_no,
            "problem": problem["title"], "model": MODEL, "effort": EFFORT, "cost_usd": round(cost, 4),
            "spec": spec.model_dump(), "guard_errors": errors, "prechecks": checks, "diff": diff, "branch_name": branch_name,
        }
        if errors:
            print("REJECTED after 3 attempts, nothing applied:", errors)
            record["status"] = "rejected by pre-check" if any(e.startswith("pre-check") for e in errors) else "rejected by guard"
        else:
            applied = await apply_to_branch(
                s, branch_name, spec.summary,
                prompt=spec.new_prompt if spec.target == "prompt" else None,
                tool_descriptions={spec.tool_name: spec.new_tool_description} if spec.target == "tool_description" else None,
            )
            record.update(applied)
            print(f"branch {branch_name} ({applied['branch_id']}) · committed · verified={applied['verified']}")

    rnd = journal.next_round(folder) - 1 or 1
    out = folder / f"{rnd}_{t}_change"
    if out.with_suffix(".json").exists():  # two candidates prepared in the same minute
        out = folder / f"{rnd}_{t}_change-p{problem_no}"
    out.with_suffix(".json").write_text(json.dumps(record, indent=1, ensure_ascii=False))
    out.with_suffix(".md").write_text(
        f"# Change · {problem['title']}\n\n_{t} · {MODEL} · ${cost:.3f} · branch `{branch_name}` · {record['status']}_\n\n"
        f"**Summary:** {spec.summary}\n\n**Rationale:** {spec.rationale}\n\n"
        + (f"**Guard errors:** {errors}\n\n" if errors else "")
        + f"```diff\n{diff}\n```\n"
    )
    journal.add({
        "id": f"{folder.name}/{out.name}", "time": t, "kind": "change", "label": label,
        "file": f"{out.relative_to(journal.REPO)}.md", "branch_name": branch_name,
        "branch_id": record.get("branch_id"), "summary": spec.summary[:160],
        "result": f"{record['status']} · ${cost:.3f}",
    })
    entries = journal.load()
    for e in entries:
        for p in e.get("problems", []):
            if p["title"] == problem["title"]:
                p["status"] = f"testing on {branch_name}" if record["status"].startswith("applied") else record["status"]
    journal.save(entries)
    print(f"saved {out.relative_to(journal.REPO)}.md")
    record["file"] = f"{out.relative_to(journal.REPO)}.json"
    return record


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--runs", required=True, help="batch label whose newest diagnosis to use")
    p.add_argument("--problem", type=int, default=1)
    a = p.parse_args()
    asyncio.run(change(a.runs, a.problem))


if __name__ == "__main__":
    main()
