"""Hooks: code that runs BEFORE and AFTER every tool call.

EXAM LINK (D1 1.5, D3 3.1 v1.2):
- PreToolUse  = guarantee a rule BEFORE an action (block it, or require a prerequisite).
- PostToolUse = clean up results AFTER a tool runs (normalise formats, trim noise,
                record key facts) before the model sees them.
- A prompt says "please don't"; a hook makes it impossible. When a rule must hold
  every time (refund limit, identity check), use a hook.

This file mimics the Agent SDK / Claude Code hook idea in plain Python so you can see
the mechanics. In Claude Code itself, hooks live in .claude/settings.json
(see ../claude_code_config/.claude/settings.json).
"""
from dataclasses import dataclass
from datetime import datetime, timezone

from . import policy
from .tools import error


@dataclass
class HookDecision:
    allow: bool
    payload: dict | None = None   # error payload returned to the model when blocked


def pre_tool_use(name: str, args: dict, facts) -> HookDecision:
    # 1) Prerequisite gate: no order lookup / refund until identity is verified.
    if name in ("lookup_order", "process_refund") and not facts.get("verified_customer_id"):
        return HookDecision(False, error(
            "permission", False,
            "Blocked by policy hook: verify the customer with get_customer first."))

    # 2) Hard business limit: refunds above the limit can never go through automatically.
    if name == "process_refund" and args["amount_usd"] > policy.REFUND_LIMIT_USD:
        return HookDecision(False, error(
            "business_rule", False,
            f"Blocked by policy hook: refunds over ${policy.REFUND_LIMIT_USD} need human approval. "
            "Call escalate_to_human with reason 'above_refund_limit'."))

    return HookDecision(True)


STATUS_NAMES = {1: "processing", 2: "shipped", 3: "delivered", 4: "cancelled"}


def post_tool_use(name: str, result: dict, facts) -> dict:
    if result.get("isError"):
        return result

    if name == "get_customer" and len(result["matches"]) == 1:
        facts.set("verified_customer_id", result["matches"][0]["customer_id"])

    if name == "lookup_order":
        # Normalise machine formats into something the model reads reliably...
        result["status"] = STATUS_NAMES.get(result["status"], "unknown")
        result["purchased_at"] = datetime.fromtimestamp(result["purchased_at"], timezone.utc).date().isoformat()
        # ...drop fields that only waste context...
        result.pop("warehouse_notes", None)
        # ...and pin exact facts into the case-facts block (survives summaries / windows).
        facts.set(f"order {result['order_id']}", f"total ${result['total_usd']}, {result['status']}")

    if name == "process_refund":
        facts.set("refund", f"{result['refund_id']} ${result['amount_usd']} {result['status']}")

    return result
