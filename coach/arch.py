"""Architecture search (prompt-only). Tests whole ways of organising the agent against each other.

Usage:
  uv run python arch.py --list
  uv run python arch.py --only phases --dry               # propose + apply on a branch, no measuring
  uv run python arch.py --only phases --repeats 2         # one archetype, measured and compared
  uv run python arch.py --all [--ship]                    # every archetype; --ship sends the winner to the gate

Two kinds of archetype:
- rewrite: Sonnet restructures the prompt, initial message or tool descriptions (guard + Opus pre-check).
- workflow: code applies a fixed workflow change (the agent's model, agent settings, a new read-only
  tool backed by an internal Twin SQL node). No model writes these.

Organizers' workflow rules (2026-11-28). verify_rules checks 1 and 2 in code after every apply;
3 and 4 hold by construction (no archetype touches pricing; the only node added is a Twin SQL select):
1. Main path unchanged: web call -> sales agent -> its prompt. New things only as tools of the agent.
2. get_catalog, price_quote, create_order keep their names and parameters; exactly one create_order.
3. A sale counts only through create_order at the price_quote price (no archetype touches pricing).
4. No outside services: new nodes are internal Twin SQL only, no webhooks or external APIs.

Per archetype: Sonnet rewrites the configuration in that structure, keeping every Nimbus fact and
every working rule → the same code guard and Opus pre-check as change.py → apply on a new branch
arch-<HHMM>-<slug> → measure public + holdout and compare with the baseline (run._test_and_decide,
dry) → rank. Writes reviews/<NN>_arch/<round>_<HHMM>_arch.md (+ .json) and an index entry.
"""

import argparse
import asyncio
import json
import re
from datetime import datetime

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, Field

import change as change_step
import context
import decide as decide_step
import hr
import journal
import pool as pool_step

load_dotenv(journal.REPO / ".env")

ARCHETYPES: dict[str, dict] = {
    "phases": {
        "hypothesis": "One section per call phase with one rule per place makes the agent follow the sales process in order, so fewer buyers are lost to skipped discovery or a missing close.",
        "fields": ["prompt"],
        "instruction": "Restructure the prompt into sections, one per call phase, in this order: Opening, Discovery, Offer, Objections, Close. Put each existing rule in the one phase where it applies; merge duplicates; keep every fact.",
    },
    "checklist": {
        "hypothesis": "Explicit stages with exit criteria stop the agent from quoting before it knows the needs and from ordering before a clear yes.",
        "fields": ["prompt"],
        "instruction": "Restructure the prompt as a short stage machine. For each stage give: goal, what to do, and the exit criterion that must be true before moving on (e.g. needs and budget known before quoting; an explicit yes to the recapped plan and price before create_order). Keep every fact and working rule.",
    },
    "compact": {
        "hypothesis": "A shorter prompt with the same rules is followed more reliably: less to ignore, fewer contradictions.",
        "fields": ["prompt"],
        "instruction": "Rewrite the prompt as short numbered rules under at most four headings, at most half its current length. Keep every fact and every working rule; drop only repetition and filler.",
    },
    "tools-carry-process": {
        "hypothesis": "When each tool's description says exactly when to call it, the agent calls price_quote before any price and create_order only after an explicit yes, whatever the prompt wording.",
        "fields": ["tool_descriptions"],
        "instruction": "Leave the prompt unchanged. Rewrite the descriptions of get_catalog, price_quote and create_order so each says when to call it and what must be true first (catalog before recommending; price_quote before saying any price; create_order only after the buyer explicitly said yes to the recapped plan and price from the last price_quote). Do not change tool names or parameters.",
    },
    "opener": {
        "hypothesis": "A greeting that says who and why in one breath and asks one discovery question keeps impatient buyers on the line.",
        "fields": ["initial_message"],
        "instruction": "Leave the prompt unchanged. Write a new initial message: who is calling and why in one sentence, then one short question about what the buyer needs. No prices, no plan names.",
    },
    # ---- workflow archetypes (applied by code, see WORKFLOW_APPLY) ----
    "facts-tool": {
        "kind": "workflow",
        "hypothesis": "A tool that reads Nimbus's live terms (company docs, discount policy) answers commitment, fee and discount questions with today's facts, even after the catalog or policy changes.",
        "change": "New tool get_company_facts (no parameters) on the agent, backed by a read-only Twin SQL node over company_docs and discount_policy.",
    },
    "fillers-off": {
        "kind": "workflow",
        "hypothesis": "Without time fillers the agent's turns stay short, which impatient buyers reward.",
        "change": "Agent setting disable_time_fillers = true.",
    },
    "quote-announce": {
        "kind": "workflow",
        "hypothesis": "Saying a short line while price_quote runs avoids silences that make buyers hang up during the price check.",
        "change": "price_quote speaks an AI line while it runs (message type ai). Name, parameters and description unchanged.",
    },
}

# The agent's model, one archetype per candidate (prompt and everything else unchanged).
MODELS = ["claude-sonnet-5-5", "gpt-5.6-terra", "gpt-6-luna", "gemini-3.8-flash-medium"]
for _m in MODELS:
    ARCHETYPES[f"model-{_m}"] = {
        "kind": "workflow",
        "hypothesis": f"The same prompt on {_m} follows the sales process and tool rules more reliably than the current model.",
        "change": f"Prompt node model set to {_m}.",
    }
ARCHETYPES = {k: ({"kind": "rewrite", **v} if "kind" not in v else v) for k, v in ARCHETYPES.items()}

AGENT_NODE = "01a21e9b-6ff3-7995-b6d1-e845a231f315"
WEB_CALL_NODE = "01a21e9b-6ff3-7995-b6d1-e84841a333e2"
TWIN_SQL_EVENT = "7cd1c085-aedf-4ccc-94d4-a3f2011e982a"  # same internal event as Read catalog / Compute quote
FACTS_SQL = ("select json_build_object("
             "'company_docs',(select json_agg(d) from company_docs d),"
             "'discount_policy',(select json_agg(p) from discount_policy p)) as facts")
_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


def _new_id(result, *keys: str, exclude: tuple[str, ...] = ()) -> str:
    """The new node's id from an add_* answer; never an echoed parent, event, workflow or branch id."""
    text = json.dumps(result)
    skip = {hr.WORKFLOW_ID, hr.DEV_BRANCH_ID, TWIN_SQL_EVENT, context.PROMPT_NODE, AGENT_NODE, *exclude}
    for k in keys:
        for m in re.finditer(rf'"{k}"\s*:\s*"({_UUID})"', text):
            if m.group(1) not in skip:
                return m.group(1)
    raise RuntimeError(f"no new id ({keys}) in {text[:400]}")


async def _apply_facts_tool(s, target: dict, branch_id: str) -> str:
    tool = await hr.call(s, "add_tool", target=target, prompt_node_id=context.PROMPT_NODE, name="get_company_facts",
                         description="Nimbus's current terms: commitment, setup fee, portability, other fees and the discount policy. "
                                     "Call it when the buyer asks about commitment, fees, contract terms or discounts, before answering.",
                         messageType="none", messageDescription="", messageExample="", parameters=[],
                         summary="read-only company facts tool")
    tool_id = _new_id(tool, "tool_node_id", "node_id", "id", exclude=(branch_id,))
    node = await hr.call(s, "add_node", target=target, op_type="actionAdded", parent_id=tool_id, event_id=TWIN_SQL_EVENT,
                         name="Read company facts", title="Read company facts", summary="Twin SQL: company_docs + discount_policy")
    node_id = _new_id(node, "node_id", "id", exclude=(branch_id, tool_id))
    await hr.call(s, "update_node_config", target=target, node_id=node_id, title="Company facts query",
                  summary="read-only query", configurationUpdateJson=json.dumps({"sql": FACTS_SQL, "maxRows": 1, "environment": "production"}))
    synced = await hr.call(s, "sync_tool_call_result", use_case_id=hr.WORKFLOW_ID, branch_id=branch_id, tool_id=tool_id)
    fields = [f["path"] for f in _walk_fields(synced) if f.get("node_id", node_id) == node_id]
    if not fields:
        raise RuntimeError("get_company_facts: the query result has no fields to expose; the agent would see nothing")
    await hr.call(s, "set_tool_call_result_visibility", use_case_id=hr.WORKFLOW_ID, branch_id=branch_id,
                  tool_id=tool_id, node_id=node_id, exposed_fields=fields)
    return f"+ tool get_company_facts ({tool_id}) -> Twin SQL node {node_id}: {FACTS_SQL}\n+ exposed fields: {fields}"


def _walk_fields(obj) -> list[dict]:
    """Every {path: …} entry anywhere in a sync_tool_call_result answer."""
    out = []
    if isinstance(obj, dict):
        if isinstance(obj.get("path"), str):
            out.append(obj)
        for v in obj.values():
            out += _walk_fields(v)
    elif isinstance(obj, list):
        for v in obj:
            out += _walk_fields(v)
    return out


async def _apply_fillers_off(s, target: dict, branch_id: str) -> str:
    await hr.call(s, "update_node_config", target=target, node_id=AGENT_NODE, title="Time fillers off",
                  summary="disable_time_fillers", configurationUpdateJson=json.dumps({"disable_time_fillers": True}))
    return "~ agent setting disable_time_fillers: (default) -> true"


async def _apply_quote_announce(s, target: dict, branch_id: str) -> str:
    cur = (await context.tool_configs(s, branch_id))["price_quote"]
    params = cur.get("parameters")
    if not params:
        raise RuntimeError("price_quote: can't read its parameters; refusing to update it")
    keep = ("name", "description", "required", "binding")
    await hr.call(s, "update_tool", target=target, tool_node_id=context.TOOL_NODES["price_quote"],
                  description=cur.get("description") or "", messageType="ai",
                  messageDescription="One short line saying you are checking the exact price now.",
                  messageExample="One moment, I'm checking the exact price for you.", summary="announce while quoting",
                  parameters=[{k: (p[k] if k != "description" else (p[k] or "")) for k in keep if k in p} for p in params])
    return "~ price_quote message: none -> ai ('One moment, I'm checking the exact price for you.')"


async def _apply_model(s, target: dict, branch_id: str, model: str) -> str:
    before = (await context.agent_config(s, branch_id)).get("model")
    await hr.call(s, "suggest_model", target=target, prompt_node_id=context.PROMPT_NODE, modelId=model,
                  reasoning=f"architecture search: same prompt on {model}")
    return f"~ prompt model: {before} -> {model}"


async def apply_workflow(s, name: str, branch_id: str) -> str:
    target = {"type": "branch", "use_case_id": hr.WORKFLOW_ID, "branch_id": branch_id}
    if name.startswith("model-"):
        return await _apply_model(s, target, branch_id, name[len("model-"):])
    return await {"facts-tool": _apply_facts_tool, "fillers-off": _apply_fillers_off,
                  "quote-announce": _apply_quote_announce}[name](s, target, branch_id)


async def _children(s, branch_id: str, node_id: str) -> dict:
    return await hr.call(s, "inspect_workflow_node", node_id=node_id,
                         target={"type": "branch", "use_case_id": hr.WORKFLOW_ID, "branch_id": branch_id})


def _parent(info) -> str | None:
    """Parent node id from an inspect_workflow_node answer, wherever the key sits."""
    if isinstance(info, dict):
        for k in ("parent_id", "parentId"):
            if isinstance(info.get(k), str):
                return info[k]
        p = info.get("parent")
        if isinstance(p, dict) and isinstance(p.get("id"), str):
            return p["id"]
        if isinstance(p, str):
            return p
        for v in info.values():
            found = _parent(v) if isinstance(v, dict) else None
            if found:
                return found
    return None


async def verify_rules(s, branch_id: str, before_tools: dict) -> list[str]:
    """Organizers' conditions 1 and 2, checked on the branch after any change. Fails closed.

    Conditions 3 (sales only through create_order at the price_quote price) and 4 (no outside services)
    hold by construction: no archetype touches pricing, and the only node any archetype adds is an
    internal, read-only Twin SQL select.
    """
    errors = []
    agent = await _children(s, branch_id, AGENT_NODE)
    prompt = await _children(s, branch_id, context.PROMPT_NODE)
    if _parent(agent) != WEB_CALL_NODE:
        errors.append(f"rule 1: the sales agent's parent is {_parent(agent)}, not the web call")
    if _parent(prompt) != AGENT_NODE:
        errors.append(f"rule 1: the prompt's parent is {_parent(prompt)}, not the sales agent")
    after = await context.tool_configs(s, branch_id)
    sig = lambda t: (t.get("name"), [(p.get("name"), p.get("description"), bool(p.get("required")))  # noqa: E731
                                     for p in t.get("parameters", [])])
    for name in context.TOOL_NODES:
        if sig(after[name]) != sig(before_tools[name]):
            errors.append(f"rule 2: {name} name or parameters changed")
    n_orders = len(re.findall(r"\bcreate_order\b", str(prompt)))
    if n_orders != 1:
        errors.append(f"rule 2: expected exactly one create_order under the prompt, saw {n_orders} (or couldn't read it)")
    return errors

SYSTEM = """You restructure the configuration of an outbound telecom sales agent (Pablo, Nimbus Telecom) on HappyRobot.
You may change only what the archetype asks for: the prompt, the initial message, or tool descriptions.
- Keep every Nimbus fact and every rule from the current prompt that is not repeated or contradictory. One source per rule.
- Facts and numbers must come from Nimbus's data below or the current text. Never invent prices, fees, terms or features.
- Never rename tools or change their parameters. Never add anything meant to trick the buyer.
- General rules only, never "if the buyer says X, say Y".
- Never give the agent an exit from the sale (callback, "check with Nimbus", "send the details"), and never make it volunteer a higher later price, a fee or a discount nobody asked for.
- English, the agent's own voice, short plain sentences.
Return the complete new value of every field you change, and empty strings for fields you don't change."""


class ArchSpec(BaseModel):
    new_prompt: str = Field(description="Complete new prompt markdown, or '' if the prompt is unchanged")
    new_initial_message: str = Field(description="Complete new initial message, or '' if unchanged")
    new_tool_descriptions: dict[str, str] = Field(description="tool name -> complete new description, only for changed tools")
    summary: str = Field(description="One line: what changed and where")
    rationale: str = Field(description="Two sentences: why this structure sells more for any buyer")


def _guard(spec: ArchSpec, arch: dict, cfg: dict, facts: dict, old_initial: str | None) -> list[str]:
    errors = []
    allowed_fields = set(arch["fields"])
    changed = {f for f, v in (("prompt", spec.new_prompt), ("initial_message", spec.new_initial_message),
                              ("tool_descriptions", spec.new_tool_descriptions)) if v}
    if not changed:
        errors.append("nothing changed")
    if changed - allowed_fields:
        errors.append(f"changed fields not allowed for this archetype: {sorted(changed - allowed_fields)}")
    if spec.new_prompt:  # reuse change.py's prompt guard
        errors += change_step.guard(change_step.ChangeSpec(target="prompt", tool_name="", new_prompt=spec.new_prompt,
                                                           new_tool_description="", summary=spec.summary, rationale=""), cfg, facts)
    for name, desc in spec.new_tool_descriptions.items():
        errors += change_step.guard(change_step.ChangeSpec(target="tool_description", tool_name=name, new_prompt="",
                                                           new_tool_description=desc, summary=spec.summary, rationale=""), cfg, facts)
    if spec.new_initial_message:
        allowed = change_step._numbers(old_initial or "") | change_step._numbers(json.dumps(facts))
        invented = sorted(change_step._numbers(spec.new_initial_message) - allowed)
        if invented:
            errors.append(f"numbers in the initial message not in Nimbus data: {invented}")
        if len(spec.new_initial_message) > 400:
            errors.append("initial message longer than 400 characters")
    return errors


def _diff_all(spec: ArchSpec, cfg: dict, old_initial: str | None) -> str:
    parts = []
    if spec.new_prompt:
        parts.append("### prompt\n" + change_step._diff(cfg["prompt"], spec.new_prompt))
    for name, desc in spec.new_tool_descriptions.items():
        parts.append(f"### tool {name}\n" + change_step._diff(str(cfg["tools"].get(name, "")), desc))
    if spec.new_initial_message:
        parts.append("### initial message\n" + change_step._diff(old_initial or "(unknown)", spec.new_initial_message))
    return "\n\n".join(parts)


async def propose_and_apply(s, name: str, base: str, dry_apply: bool = False) -> dict:
    """One archetype → a committed branch (or a rejection). Returns a change-like record for decide.py."""
    arch = ARCHETYPES[name]
    if arch["kind"] == "workflow":
        return await _workflow_record(s, name, base)
    cfg = await context.agent_config(s, hr.DEV_BRANCH_ID)
    facts = await context.nimbus_facts(s)
    old_initial = await context.initial_message(s, hr.DEV_BRANCH_ID)
    if "initial_message" in arch["fields"] and old_initial is None:
        print("note: current initial message not readable with this account; numbers checked against Nimbus data only")
    user = "\n\n".join([
        f"## Archetype: {name}", arch["instruction"],
        "## Current prompt", cfg["prompt"],
        "## Current tool descriptions", context.dumps(cfg["tools"]),
        "## Current initial message", old_initial or "(not readable)",
        "## Nimbus data (read-only)", context.dumps(facts),
        "Rewrite now.",
    ])
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": user}]
    cost, errors, checks = 0.0, [], []
    selling = await asyncio.to_thread(change_step._selling_runs, base)
    spec = None
    for attempt in (1, 2, 3):
        resp = await asyncio.to_thread(client.messages.parse, model=change_step.MODEL, max_tokens=16000, system=SYSTEM, messages=messages,
                                     output_format=ArchSpec, output_config={"effort": change_step.EFFORT})
        if resp.stop_reason == "refusal":
            raise RuntimeError(f"model refused: {resp.stop_details}")
        spec = resp.parsed_output
        cost += resp.usage.input_tokens / 1e6 * change_step.PRICE_IN + resp.usage.output_tokens / 1e6 * change_step.PRICE_OUT
        errors = _guard(spec, arch, cfg, facts, old_initial)
        if not errors:
            pc, pc_cost = await asyncio.to_thread(change_step.precheck, spec, _diff_all(spec, cfg, old_initial), selling)
            cost += pc_cost
            checks.append(pc.model_dump())
            if pc.veto:
                errors = [f"pre-check: {r}" for r in pc.reasons] or ["pre-check veto"]
        print(f"[{name}] attempt {attempt}: {errors or 'guard ok · pre-check ok'}")
        if not errors:
            break
        messages += [{"role": "assistant", "content": resp.content},
                     {"role": "user", "content": f"The rewrite failed these checks: {errors}. Fix only what causes them and return the full rewrite again."}]

    t = journal.stamp()
    branch_name = f"arch-{datetime.now():%H%M%S}-{name}"
    record = {
        "kind": "arch", "archetype": name, "label": base, "diagnosis": None, "problem_no": None,
        "problem": f"architecture: {name}", "hypothesis": arch["hypothesis"], "model": change_step.MODEL,
        "effort": change_step.EFFORT, "cost_usd": round(cost, 4), "guard_errors": errors, "prechecks": checks,
        "branch_name": branch_name, "diff": _diff_all(spec, cfg, old_initial) if spec else "",
        "spec": {"summary": spec.summary if spec else "", "rationale": spec.rationale if spec else "",
                 **(spec.model_dump() if spec else {})},
    }
    if errors:
        record["status"] = "rejected by pre-check" if any(e.startswith("pre-check") for e in errors) else "rejected by guard"
    else:
        applied = await change_step.apply_to_branch(
            s, branch_name, spec.summary,
            prompt=spec.new_prompt or None,
            tool_descriptions=spec.new_tool_descriptions or None,
            initial_message=spec.new_initial_message or None,
        )
        record.update(applied)
        rule_errors = await verify_rules(s, applied["branch_id"], await context.tool_configs(s, hr.DEV_BRANCH_ID))
        if rule_errors:
            record.update(guard_errors=rule_errors, status="rejected by rule check", branch_id=None)
        print(f"[{name}] branch {branch_name} ({applied['branch_id']}) · committed · verified={applied['verified']} · {rule_errors or 'rules ok'}")
    return record


async def _workflow_record(s, name: str, base: str) -> dict:
    """Workflow archetype: branch, code applies the change, commit, then the rules are verified."""
    arch = ARCHETYPES[name]
    branch_name = re.sub(r"[^a-z0-9-]+", "-", f"arch-{datetime.now():%H%M%S}-{name}".lower())[:60]
    record = {
        "kind": "arch", "archetype": name, "label": base, "diagnosis": None, "problem_no": None,
        "problem": f"architecture: {name}", "hypothesis": arch["hypothesis"], "model": "code (no model)",
        "effort": None, "cost_usd": 0.0, "guard_errors": [], "prechecks": [], "branch_name": branch_name,
        "spec": {"summary": arch["change"], "rationale": arch["hypothesis"]},
    }
    try:
        branch_id = await change_step._branch_id(s, branch_name)
        before_tools = await context.tool_configs(s, branch_id)
        record["diff"] = await apply_workflow(s, name, branch_id)
        commit = await hr.call(s, "commit_branch", use_case_id=hr.WORKFLOW_ID, branch_id=branch_id,
                               message=f"coach: architecture {name}: {arch['change']}"[:200])
        errors = await verify_rules(s, branch_id, before_tools)
    except Exception as e:  # noqa: BLE001 - any failure leaves the branch unmeasured, never shipped
        record.update(diff=record.get("diff", ""), guard_errors=[f"apply failed: {e}"], status="rejected by guard",
                      branch_id=None)
        print(f"[{name}] apply failed: {e}")
        return record
    record.update(branch_id=branch_id if not errors else None, commit=commit, guard_errors=errors,
                  status="applied" if not errors else "rejected by rule check")
    print(f"[{name}] branch {branch_name} · {record['status']} · {errors or 'rules ok'}")
    return record


async def _safe_propose(s, name: str, base: str) -> dict:
    """propose_and_apply, but one archetype's crash doesn't take the others down with it."""
    try:
        return await propose_and_apply(s, name, base)
    except Exception as e:  # noqa: BLE001 - recorded as a rejection, never measured or shipped
        print(f"[{name}] failed: {e}")
        arch = ARCHETYPES[name]
        return {"kind": "arch", "archetype": name, "label": base, "diagnosis": None, "problem_no": None,
                "problem": f"architecture: {name}", "hypothesis": arch["hypothesis"], "model": change_step.MODEL,
                "effort": None, "cost_usd": 0.0, "guard_errors": [f"failed: {str(e)[:300]}"], "prechecks": [],
                "branch_name": "(none)", "branch_id": None, "diff": "", "status": "rejected (error)",
                "spec": {"summary": "", "rationale": ""}}


def _save(folder, rnd: int, t: str, name: str, record: dict) -> str:
    out = folder / f"{rnd}_{t}_arch-{name}"
    out.with_suffix(".json").write_text(json.dumps(record, indent=1, ensure_ascii=False))
    out.with_suffix(".md").write_text(
        f"# Architecture · {name}\n\n_{t} · {record['model']} · ${record['cost_usd']:.3f} · branch `{record['branch_name']}` · {record['status']}_\n\n"
        f"**Hypothesis:** {record['hypothesis']}\n\n**Summary:** {record['spec']['summary']}\n\n"
        f"**Rationale:** {record['spec']['rationale']}\n\n"
        + (f"**Guard errors:** {record['guard_errors']}\n\n" if record["guard_errors"] else "")
        + f"```diff\n{record['diff']}\n```\n"
    )
    return f"{out.relative_to(journal.REPO)}.json"


def _score(result: dict | None) -> tuple:
    """Rank key: public sales gain, holdout sales gain, revenue gain (bigger is better)."""
    if not result:
        return (-999, -999, -1e9)
    cmp = json.loads((journal.REPO / result["compare"]).read_text())
    pub, hold = cmp["public"]["delta"], (cmp.get("holdout") or {}).get("delta", {})
    return (pub.get("sales", 0), hold.get("sales", 0), pub.get("revenue", 0))


async def search(names: list[str], base: str, repeats: int, do_ship: bool, dry: bool) -> dict:
    import run as run_step  # reuse the loop's measure → compare → decide for each candidate

    folder = journal.batch_dir("arch")
    rnd = journal.next_round(folder)
    t = journal.stamp()
    results = []
    # Pipelined: all archetypes are proposed and applied at once (model calls run in threads), then all
    # their batches share the test pool at once, then each is decided in order (no ship here).
    async with hr.connect() as s:
        recs = await asyncio.gather(*(_safe_propose(s, n, base) for n in names))
    for rec in recs:
        rec["file"] = _save(folder, rnd, t, rec["archetype"], rec)
    measured = [r for r in recs if r.get("branch_id") and not dry]
    holdouts = await asyncio.gather(*(
        run_step._execute(rec, f"carch{rnd}-{rec['archetype']}", f"{base}-holdout", repeats,
                          pool_step.CANDIDATE + i) for i, rec in enumerate(measured)), return_exceptions=True)
    holdout_of = {}
    for rec, h in zip(measured, holdouts):
        if isinstance(h, BaseException):  # its batch failed: not decided, never shipped; the others go on
            print(f"[{rec['archetype']}] measure failed: {h}")
            rec["status"] = "measure failed"
        else:
            holdout_of[rec["archetype"]] = h
    measured = [r for r in measured if r["archetype"] in holdout_of]
    for rec in recs:
        res = None
        if rec in measured:
            res, _ = await run_step._retire(rec, f"carch{rnd}-{rec['archetype']}", holdout_of[rec["archetype"]],
                                            base, f"{base}-holdout", repeats, do_ship=False)
        results.append({"archetype": rec["archetype"], "branch": rec["branch_name"], "status": rec["status"],
                        "cost_usd": rec["cost_usd"], "file": rec["file"], "decision": res})

    ranked = sorted(results, key=lambda r: _score(r["decision"]), reverse=True)
    lines = [f"# Architecture search · round {rnd} · {t}", "", f"Baseline `{base}` · repeats {repeats} · "
             + ("dry (no measuring)" if dry else "measured on public + holdout"), "",
             "| Rank | Archetype | Branch | Status | Gate / outcome |", "|---|---|---|---|---|"]
    for i, r in enumerate(ranked, 1):
        d = r["decision"] or {}
        lines.append(f"| {i} | {r['archetype']} | `{r['branch']}` | {r['status']} | {d.get('outcome', '—')} |")
    # Winner = best-ranked archetype that passed the gate AND that the judge did not veto.
    winner = next((r for r in ranked if r["decision"] and r["decision"].get("gate_pass")
                   and not r["decision"]["verdict"].get("veto")), None)
    lines += ["", f"Winner: **{winner['archetype']}** (`{winner['branch']}`)" if winner else "Winner: none passed the gate."]
    summary_path = folder / f"{rnd}_{t}_arch"
    summary_path.with_suffix(".md").write_text("\n".join(lines) + "\n")
    summary_path.with_suffix(".json").write_text(json.dumps({"round": rnd, "base": base, "ranked": ranked}, indent=1))
    journal.add({"id": f"{folder.name}/{summary_path.name}", "time": t, "kind": "arch",
                 "file": f"{summary_path.relative_to(journal.REPO)}.md",
                 "summary": f"architecture search: {', '.join(names)}",
                 "result": f"winner {winner['archetype']}" if winner else "no winner"})
    print("\n".join(lines))

    deployed = None
    if winner and do_ship:
        # Already gated and judged once (dry): ship it without a second judge run.
        dec = winner["decision"]
        if datetime.now().strftime("%H:%M") > decide_step.DEADLINE:
            print(f"winner {winner['archetype']} not shipped: past {decide_step.DEADLINE}")
        else:
            print(f"shipping winner {winner['archetype']} (gate passed, no veto) …")
            change_rec = json.loads((journal.REPO / winner["file"]).read_text())
            change_rec["file"] = winner["file"].replace(".json", ".md")
            change_rec.setdefault("evidence_runs", [])
            cmp = json.loads((journal.REPO / dec["compare"]).read_text())
            async with hr.connect() as s:
                ship_info = await decide_step.ship(s, change_rec)
            entry = decide_step.log_changelog(change_rec, cmp, dec["gate"], decide_step.Verdict(**dec["verdict"]),
                                              "deployed", ship_info)
            print("\n" + entry)
            journal.add({"id": f"{folder.name}/{summary_path.name}-ship", "time": journal.stamp(), "kind": "decision",
                         "file": f"{summary_path.relative_to(journal.REPO)}.md",
                         "summary": f"architecture {winner['archetype']} shipped", "result": "deployed"})
            deployed = {"base": dec["cand"], "holdout": dec.get("holdout_cand")}
    return {"ranked": ranked, "winner": winner, "deployed": deployed}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--list", action="store_true")
    p.add_argument("--only", nargs="+", choices=sorted(ARCHETYPES), help="archetypes to test")
    p.add_argument("--all", action="store_true")
    p.add_argument("--base", default="baseline", help="label of the batch measuring development-branch now")
    p.add_argument("--repeats", type=int, default=2)
    p.add_argument("--dry", action="store_true", help="propose + apply on branches, no measuring")
    p.add_argument("--ship", action="store_true", help="send the winner through decide.py's gate and ship it")
    a = p.parse_args()
    if a.list or not (a.only or a.all):
        for n, arch in ARCHETYPES.items():
            what = ", ".join(arch["fields"]) if arch["kind"] == "rewrite" else arch["change"]
            print(f"{n:<34} {arch['kind']:<9} {what}")
        return
    names = sorted(ARCHETYPES) if a.all else a.only
    asyncio.run(search(names, a.base, a.repeats, a.ship and not a.dry, a.dry))


if __name__ == "__main__":
    main()
