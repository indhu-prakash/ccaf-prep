"""Tool definitions + implementations for the support agent.

EXAM LINK (D2 2.1-2.3):
- Each description says WHAT the tool does, its INPUTS, what it RETURNS, and WHEN to use it
  (and when NOT to). Descriptions are the main thing Claude uses to pick a tool.
- Few, focused tools (4 here). Too many tools = worse selection + more context used.
- `strict: True` + `additionalProperties: False` -> inputs always match the schema.
  Optional fields are listed in `required` but allow null (strict mode needs every
  property in `required`).
- Errors are STRUCTURED: category + retryable flag + human-readable message, returned as a
  tool_result with is_error=True. The agent can then decide: retry, fix input, or escalate.
  An empty result ("no orders") is a SUCCESS with an empty list - not an error.
"""
import json

TOOLS = [
    {
        "name": "get_customer",
        "description": (
            "Look up a customer account by email or customer ID. Returns a list of matches "
            "(customer_id, name, email, verified). Use this FIRST to verify identity before any "
            "order lookup or refund. If several customers match, ask the user for another identifier."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {"anyOf": [{"type": "string"}, {"type": "null"}], "description": "Customer email, or null"},
                "customer_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "description": "e.g. C-1001, or null"},
            },
            "required": ["email", "customer_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "lookup_order",
        "description": (
            "Get one order by order ID for a VERIFIED customer. Returns order_id, status, total_usd, "
            "items and purchase date. Use to check what was bought and what can be refunded. "
            "Does not change anything."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string"},
                "order_id": {"type": "string", "description": "e.g. O-5001"},
            },
            "required": ["customer_id", "order_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "process_refund",
        "description": (
            "Refund an amount for one order of a verified customer. Returns refund_id and status. "
            "Only for amounts within policy; larger amounts are blocked by the system and must go "
            "to escalate_to_human."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string"},
                "order_id": {"type": "string"},
                "amount_usd": {"type": "number"},
                "reason": {"type": "string", "enum": ["duplicate_charge", "damaged", "not_received", "other"]},
            },
            "required": ["customer_id", "order_id", "amount_usd", "reason"],
            "additionalProperties": False,
        },
    },
    {
        "name": "escalate_to_human",
        "description": (
            "Hand the case to a human agent. The human does NOT see this conversation, so the summary "
            "must stand on its own: who, what happened, what you already did, and what you recommend."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"anyOf": [{"type": "string"}, {"type": "null"}]},
                "reason": {
                    "type": "string",
                    "enum": ["customer_requested", "above_refund_limit", "policy_gap", "no_progress"],
                },
                "issue_summary": {"type": "string"},
                "actions_taken": {"type": "array", "items": {"type": "string"}},
                "recommended_action": {"type": "string"},
            },
            "required": ["customer_id", "reason", "issue_summary", "actions_taken", "recommended_action"],
            "additionalProperties": False,
        },
    },
]

# ---------------- fake backend data ----------------
CUSTOMERS = {
    "C-1001": {"customer_id": "C-1001", "name": "Asha Rao", "email": "asha@example.com", "verified": True},
    "C-1002": {"customer_id": "C-1002", "name": "Asha Rao", "email": "asha.r@example.com", "verified": True},
}
ORDERS = {
    "O-5001": {"order_id": "O-5001", "customer_id": "C-1001", "status": 3, "total_usd": 45.0,
               "items": ["USB-C cable"], "purchased_at": 1764547200, "warehouse_notes": "bin 44 / pallet 9 / ..."},
    "O-5002": {"order_id": "O-5002", "customer_id": "C-1001", "status": 3, "total_usd": 750.0,
               "items": ["Noise-cancelling headphones"], "purchased_at": 1764633600, "warehouse_notes": "..."},
}
_flaky_calls = {"count": 0}   # lets the demo simulate one transient timeout


def error(category: str, retryable: bool, message: str) -> dict:
    """Structured tool error (same idea as MCP's isError result)."""
    return {"isError": True, "errorCategory": category, "isRetryable": retryable, "message": message}


def execute_tool(name: str, args: dict, simulate_timeout: bool = False) -> dict:
    if name == "get_customer":
        matches = [c for c in CUSTOMERS.values()
                   if (args.get("email") and c["email"] == args["email"])
                   or (args.get("customer_id") and c["customer_id"] == args["customer_id"])]
        return {"matches": matches}              # [] is a valid "no match" answer, not an error

    if name == "lookup_order":
        if simulate_timeout and _flaky_calls["count"] == 0:
            _flaky_calls["count"] += 1
            return error("transient", True, "Order service timed out after 5s. Safe to retry.")
        order = ORDERS.get(args["order_id"])
        if order is None:
            return error("validation", False, f"Order {args['order_id']} does not exist. Ask the customer to check the ID.")
        if order["customer_id"] != args["customer_id"]:
            return error("permission", False, "This order belongs to a different customer.")
        return dict(order)

    if name == "process_refund":
        return {"refund_id": "R-9001", "status": "approved", "amount_usd": args["amount_usd"]}

    if name == "escalate_to_human":
        return {"ticket_id": "H-777", "status": "queued_for_human"}

    return error("validation", False, f"Unknown tool {name}")


def as_tool_result(tool_use_id: str, payload: dict) -> dict:
    """Wrap a payload as an API tool_result block (is_error set from the payload)."""
    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": json.dumps(payload),
        "is_error": bool(payload.get("isError")),
    }
