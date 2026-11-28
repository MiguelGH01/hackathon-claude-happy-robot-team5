"""Load what the coach's models need: the agent's prompt and tools on a branch, Nimbus facts, transcripts.

No model here. Reads only.
"""

import json

import hr
from measure import _read_transcript

PROMPT_NODE = "01a21e9b-6ff3-7995-b6d1-e841363b9957"
TOOL_NODES = {
    "get_catalog": "01a21e9b-6ff3-7995-b6d1-e849fdcc06c7",
    "price_quote": "01a21e9b-6ff3-7995-b6d1-e84716b266f8",
    "create_order": "01a21e9b-6ff3-7995-b6d1-e846e4c993e8",
}


def _target(branch_id: str) -> dict:
    return {"type": "branch", "use_case_id": hr.WORKFLOW_ID, "branch_id": branch_id}


async def agent_config(s, branch_id: str) -> dict:
    """Prompt, model and tool descriptions of the sales agent on a branch."""
    p = await hr.call(s, "get_node_schema", node_id=PROMPT_NODE, target=_target(branch_id))
    tools = {}
    for name, node_id in TOOL_NODES.items():
        t = await hr.call(s, "get_node_schema", node_id=node_id, target=_target(branch_id))
        cur = t.get("current_values", {}) if isinstance(t, dict) else {}
        tools[name] = cur.get("description") or cur
    return {
        "prompt": p["current_values"]["prompt"],
        "model": p["current_values"].get("model"),
        "tools": tools,
    }


async def tool_configs(s, branch_id: str) -> dict:
    """Full config of each sales tool (name, description, message, parameters) on a branch."""
    out = {}
    for name, node_id in TOOL_NODES.items():
        t = await hr.call(s, "get_node_schema", node_id=node_id, target=_target(branch_id))
        out[name] = t.get("current_values", {}) if isinstance(t, dict) else {}
    return out


async def initial_message(s, branch_id: str) -> str | None:
    """The agent's greeting, or None if this account can't read it (get_prompt_editing_context)."""
    try:
        r = await hr.call(s, "get_prompt_editing_context", target=_target(branch_id),
                          prompt_node_id=PROMPT_NODE, tool_node_id=None, retries=1)
    except Exception:
        return None
    node = r.get("prompt_node", {}) if isinstance(r, dict) else {}
    return node.get("initial_message")


async def nimbus_facts(s) -> dict:
    """Nimbus's read-only catalog, extras, discount policy and company docs (Twin)."""
    sql = (
        "select json_build_object("
        "'catalog',(select json_agg(c) from catalog c),"
        "'extras',(select json_agg(e) from extras e),"
        "'discount_policy',(select json_agg(d) from discount_policy d),"
        "'company_docs',(select json_agg(d) from company_docs d)) as facts"
    )
    r = await hr.call(s, "query_twin", sql=sql)
    return r["result"]["rows"][0]["facts"]


def compact_transcript(run_id: str, max_tool_chars: int = 400) -> str:
    """One line per turn; tool calls with their arguments; tool results trimmed."""
    lines = []
    for m in _read_transcript(run_id):
        role = m.get("role")
        if m.get("tool_calls"):
            for c in m["tool_calls"]:
                fn = c.get("function", {})
                lines.append(f"AGENT calls {fn.get('name')}({fn.get('arguments')})")
        elif role == "tool":
            content = str(m.get("content"))
            if "Read catalog" in content:
                content = "<catalog: plans and extras>"
            lines.append(f"TOOL -> {content[:max_tool_chars]}")
        elif m.get("content"):
            who = "AGENT" if role == "assistant" else "BUYER"
            lines.append(f"{who}: {m['content']}")
    return "\n".join(lines)


def run_header(row: dict) -> str:
    outcome = "SALE" if row.get("sale") else "NO SALE"
    flags = [k for k in ("over_budget", "over_discount") if row.get(k)]
    if row.get("lost") and row["lost"] not in ("no order", "no explicit yes"):
        flags.append(row["lost"].replace(" ", "_"))
    return (
        f"### {row['test']} #{row['rep']} · run {row.get('run_id')} · {outcome} · "
        f"orders={row.get('orders')} northstar={row.get('northstar')} fee={row.get('fee')} "
        f"discount={row.get('discount_pct')}% revenue={row.get('revenue')}"
        + (f" flags={','.join(flags)}" if flags else "")
    )


def dumps(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False)
