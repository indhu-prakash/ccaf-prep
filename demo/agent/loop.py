"""The agentic loop - the core of every Claude agent.

EXAM LINK (D1 1.1, 1.5):
- Loop on `stop_reason`:  "tool_use" -> run tools, send results, call again.
                          "end_turn" -> Claude is done.
  NOT on "did the text say 'done'", NOT on a fixed number of iterations.
- Append the WHOLE assistant content (all blocks) to history, then ONE user message with
  ALL tool_result blocks (matched by tool_use_id).
- Every tool call passes through pre/post hooks (hooks.py).
- A turn cap (like --max-turns) stops runaway loops; the ORCHESTRATOR (this code) then
  guarantees an outcome - here it escalates - however the loop ended.
"""
import json

from . import hooks, policy
from .llm import MODEL
from .tools import TOOLS, as_tool_result, execute_tool


def _say(log, who, msg):
    log(f"    {who:<10} {msg}")


def run_agent(client, system: str, user_msg: str, facts, *, log=print,
              max_turns: int = policy.MAX_AGENT_TURNS, simulate_timeout=False) -> str:
    messages = [{"role": "user", "content": user_msg}]
    _say(log, "customer:", user_msg)

    for turn in range(1, max_turns + 1):
        resp = client.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=system + facts.render(),      # case facts re-sent every request
            tools=TOOLS,
            messages=messages,
        )

        for b in resp.content:
            if b.type == "text" and b.text.strip():
                _say(log, "claude:", b.text.strip())

        if resp.stop_reason == "end_turn":
            return f"escalated ({facts.get('escalated')})" if facts.get("escalated") else "resolved"
        if resp.stop_reason != "tool_use":       # max_tokens, refusal, ...: stop and report
            _say(log, "loop:", f"stopped with stop_reason={resp.stop_reason}")
            return f"stopped:{resp.stop_reason}"

        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for b in (blk for blk in resp.content if blk.type == "tool_use"):
            _say(log, "tool call:", f"{b.name}({json.dumps(b.input)})")
            decision = hooks.pre_tool_use(b.name, b.input, facts)
            if not decision.allow:
                payload = decision.payload
                _say(log, "PRE-HOOK:", f"BLOCKED -> {payload['message']}")
            else:
                payload = execute_tool(b.name, b.input, simulate_timeout=simulate_timeout)
                payload = hooks.post_tool_use(b.name, payload, facts)
                tag = "ERROR" if payload.get("isError") else "result"
                _say(log, f"{tag}:", json.dumps(payload)[:160])
            results.append(as_tool_result(b.id, payload))
            if b.name == "escalate_to_human" and decision.allow:
                facts.set("escalated", payload.get("ticket_id"))
        messages.append({"role": "user", "content": results})   # ALL results in ONE message

    # Turn cap reached. Don't trust the model to have finished - code guarantees the outcome.
    _say(log, "loop:", f"hit max_turns={max_turns}; orchestrator escalates automatically")
    execute_tool("escalate_to_human", {})
    return "escalated_by_orchestrator"
