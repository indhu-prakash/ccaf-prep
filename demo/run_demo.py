"""Run every demo scenario and print what happens, step by step.

    python run_demo.py            # all scenarios
    python run_demo.py 2 8        # only scenarios 2 and 8

Offline by default (a scripted "fake Claude" - no API key, no cost).
Live mode: pip install anthropic, then `ant auth login` + set DEMO_LIVE=1
(or set ANTHROPIC_API_KEY). In live mode the real model decides every step,
so its path may differ from the offline script - the hooks still enforce the rules.
"""
import json
import sys

from agent import policy
from agent.context import CaseFacts, sliding_window
from agent.coordinator import coordinate
from agent.extraction import extract
from agent.llm import get_client, live_available, response, text, tool_use
from agent.loop import run_agent

sys.stdout.reconfigure(encoding="utf-8")

SYSTEM = f"""You are a customer support agent for an online electronics store.
Tools: get_customer, lookup_order, process_refund, escalate_to_human.
Always verify the customer before looking up orders or refunding.
Refund limit for you: ${policy.REFUND_LIMIT_USD}.

{policy.ESCALATION_RULES}

{policy.FEW_SHOT}"""


def header(n, title, lesson):
    print(f"\n{'=' * 78}\n[{n}] {title}\n    EXAM LESSON: {lesson}\n{'-' * 78}")


# ------------------------------------------------------------------ scenarios
def s1_happy_path():
    header(1, "Happy path: verify -> look up -> refund within limit",
           "Loop runs while stop_reason == 'tool_use' and ends on 'end_turn'.")
    script = [
        response(text("Sorry about that! Let me verify your account."),
                 tool_use("get_customer", {"email": "asha@example.com", "customer_id": None})),
        response(tool_use("lookup_order", {"customer_id": "C-1001", "order_id": "O-5001"})),
        response(tool_use("process_refund", {"customer_id": "C-1001", "order_id": "O-5001",
                                             "amount_usd": 45.0, "reason": "duplicate_charge"})),
        response(text("Done - refund R-9001 for $45.00 is approved. It will show in 3-5 days.")),
    ]
    facts = CaseFacts()
    out = run_agent(get_client(script), SYSTEM,
                    "I was charged twice for order O-5001, my email is asha@example.com", facts)
    print(f"    OUTCOME: {out}{facts.render()}")


def s2_refund_over_limit():
    header(2, "Refund above the limit -> PreToolUse hook blocks -> agent escalates",
           "Rules that MUST hold go in code (hook), not only in the prompt. Handoff summary is structured.")
    script = [
        response(tool_use("get_customer", {"email": "asha@example.com", "customer_id": None})),
        response(tool_use("lookup_order", {"customer_id": "C-1001", "order_id": "O-5002"})),
        response(tool_use("process_refund", {"customer_id": "C-1001", "order_id": "O-5002",
                                             "amount_usd": 750.0, "reason": "damaged"})),
        response(text("That amount needs a supervisor's approval, so I'm handing this over."),
                 tool_use("escalate_to_human", {
                     "customer_id": "C-1001", "reason": "above_refund_limit",
                     "issue_summary": "Headphones (order O-5002, $750, delivered) arrived damaged; customer wants a full refund.",
                     "actions_taken": ["Verified customer C-1001", "Confirmed order O-5002 total $750",
                                       "Refund attempt blocked: over $500 limit"],
                     "recommended_action": "Approve full $750 refund after photo check."})),
        response(text("A specialist has your case (ticket H-777) and will contact you within 24h.")),
    ]
    out = run_agent(get_client(script), SYSTEM,
                    "My $750 headphones (order O-5002) arrived broken. Email asha@example.com. Refund please.",
                    CaseFacts())
    print(f"    OUTCOME: {out}")


def s3_prerequisite_gate():
    header(3, "Agent skips identity check -> hook enforces the prerequisite",
           "Programmatic prerequisite gate: the tool simply cannot run until verification is done.")
    script = [
        response(tool_use("process_refund", {"customer_id": "C-1001", "order_id": "O-5001",
                                             "amount_usd": 45.0, "reason": "duplicate_charge"})),
        response(text("I need to verify you first."),
                 tool_use("get_customer", {"email": "asha@example.com", "customer_id": None})),
        response(tool_use("process_refund", {"customer_id": "C-1001", "order_id": "O-5001",
                                             "amount_usd": 45.0, "reason": "duplicate_charge"})),
        response(text("Verified and refunded: R-9001, $45.00.")),
    ]
    out = run_agent(get_client(script), SYSTEM, "Refund the duplicate $45 on O-5001 now! asha@example.com",
                    CaseFacts())
    print(f"    OUTCOME: {out}")


def s4_transient_error_retry():
    header(4, "Transient tool error (isRetryable=true) -> agent retries",
           "Structured errors (category + retryable) let the agent choose: retry, fix input, or escalate.")
    script = [
        response(tool_use("get_customer", {"email": "asha@example.com", "customer_id": None})),
        response(tool_use("lookup_order", {"customer_id": "C-1001", "order_id": "O-5001"})),
        response(text("The order system timed out - retrying."),
                 tool_use("lookup_order", {"customer_id": "C-1001", "order_id": "O-5001"})),
        response(text("Your order O-5001 (USB-C cable, $45) was delivered on 2025-12-01.")),
    ]
    out = run_agent(get_client(script), SYSTEM, "Where is my order O-5001? asha@example.com",
                    CaseFacts(), simulate_timeout=True)
    print(f"    OUTCOME: {out}")


def s5_customer_asks_for_human():
    header(5, "Customer explicitly asks for a human -> escalate immediately",
           "Explicit request = escalate now. Frustration alone = offer to help first.")
    script = [
        response(tool_use("escalate_to_human", {
            "customer_id": None, "reason": "customer_requested",
            "issue_summary": "Customer asked for a human straight away; issue not yet stated.",
            "actions_taken": [], "recommended_action": "Call back and take the issue details."})),
        response(text("Of course - I've connected you with a person (ticket H-777).")),
    ]
    out = run_agent(get_client(script), SYSTEM, "I don't want a bot. Get me a real person.", CaseFacts())
    print(f"    OUTCOME: {out}")


def s6_max_turns_guard():
    header(6, "Runaway loop -> max_turns cap -> orchestrator guarantees an outcome",
           "A turn cap (like --max-turns) stops loops; code AFTER the loop guarantees a result.")
    script = [response(tool_use("get_customer", {"email": "nobody@example.com", "customer_id": None}))
              for _ in range(10)]
    out = run_agent(get_client(script), SYSTEM, "Help me with my account", CaseFacts(), max_turns=3)
    print(f"    OUTCOME: {out}")


def s7_sliding_window():
    header(7, "Sliding window + case-facts block",
           "A window keeps context small but drops early facts; the case-facts block keeps them exact.")
    history = []
    for i in range(1, 7):
        history.append({"role": "user", "content": f"customer message {i}"})
        history.append({"role": "assistant", "content": f"agent reply {i}"})
    facts = CaseFacts()
    facts.set("order O-5001", "total $45.0, delivered")       # learned back in turn 1
    facts.set("agreed refund", "$45 (turn 2)")
    window = sliding_window(history, keep_last=4)
    print(f"    full history: {len(history)} messages; window sends: {[m['content'] for m in window]}")
    print(f"    turn-1/2 details are gone from the window, but every request still carries:{facts.render()}")


def s8_extraction():
    header(8, "Structured extraction: schema + nullable fields + validation-retry",
           "Schema = valid shape, not correct values. Retry with the SPECIFIC error. Missing -> null.")
    doc = ("INVOICE #INV-204   Vendor: Northwind Cloud   Date: 2026-11-02\n"
           "Cloud hosting (November) ........ 1,200.00\n"
           "Premium support ................   300.00\n"
           "TOTAL DUE: 1,500.00")
    first = {"invoice_number": "INV-204", "vendor": "Northwind Cloud", "invoice_date": "2026-11-02",
             "po_number": None, "category": "other", "category_detail": "cloud hosting subscription",
             "line_items": [{"description": "Cloud hosting (November)", "amount": 1200.0},
                            {"description": "Premium support", "amount": 30.0}],   # misread on purpose
             "stated_total": 1500.0}
    fixed = json.loads(json.dumps(first))
    fixed["line_items"][1]["amount"] = 300.0
    script = [response(text(json.dumps(first))), response(text(json.dumps(fixed)))]
    data = extract(get_client(script), doc)
    print(f"    po_number = {data and data['po_number']!r}  (not in the document -> null, not invented)")


def s9_coordinator():
    header(9, "Coordinator + parallel subagents, one fails",
           "Explicit context to subagents, parallel calls, structured errors, coverage gaps, provenance.")
    report = coordinate(get_client(), "Should we enter the EV charging market in 2027?")
    print("    REPORT:", json.dumps(report, indent=2).replace("\n", "\n    "))


SCENARIOS = [s1_happy_path, s2_refund_over_limit, s3_prerequisite_gate, s4_transient_error_retry,
             s5_customer_asks_for_human, s6_max_turns_guard, s7_sliding_window, s8_extraction, s9_coordinator]

if __name__ == "__main__":
    print(f"MODE: {'LIVE (real Claude API)' if live_available() else 'OFFLINE (scripted fake Claude)'}")
    picks = [int(a) for a in sys.argv[1:]] or range(1, len(SCENARIOS) + 1)
    for n in picks:
        SCENARIOS[n - 1]()
