"""Business policy: the single source of truth for limits and escalation rules.

EXAM LINK (D1 1.4/1.5, D5 5.2):
- Rules that MUST hold (refund limit, identity check) are enforced in CODE (hooks.py),
  not only described in the prompt. Prompts are probabilistic; code is deterministic.
- Escalation uses EXPLICIT criteria + few-shot examples - never the model's
  self-reported confidence and never sentiment alone.
"""

REFUND_LIMIT_USD = 500          # above this, a human must approve
MAX_AGENT_TURNS = 8             # loop guard (like --max-turns in Claude Code)

# Explicit escalation criteria, written into the system prompt (guidance)...
ESCALATION_RULES = """\
Escalate to a human (call escalate_to_human) when ANY of these is true:
1. The customer explicitly asks for a human -> escalate immediately, do not try to resolve first.
2. The request is outside written policy, or policy is silent on it.
3. A refund above the limit is needed (the system will also block it - see tool errors).
4. You cannot make progress after a reasonable attempt.
Do NOT escalate just because the customer is frustrated: acknowledge it, offer to resolve,
and escalate only if they repeat that they want a person.
If a customer lookup returns more than one match, ask for an extra identifier
(email or order number) - never guess which customer it is."""

# ...with few-shot examples to calibrate the ambiguous cases.
FEW_SHOT = """\
<examples>
<example>Customer: "This is the third time I'm asking, I'm so annoyed!" (wants a duplicate charge refunded)
Correct: apologise, verify the customer, look up the order, refund if within policy. No escalation.</example>
<example>Customer: "I don't want a bot. Get me a person."
Correct: call escalate_to_human immediately with a structured summary.</example>
<example>Customer: "Can you match a competitor's price?" (policy says nothing about price matching)
Correct: escalate - policy is silent.</example>
</examples>"""
