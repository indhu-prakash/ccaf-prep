"""Structured data extraction with a JSON schema + a validation-retry loop.

EXAM LINK (D4 4.3-4.5, D5 5.5):
- A JSON schema guarantees SHAPE (valid JSON, right fields, right types).
  It does NOT guarantee the values are RIGHT (e.g. line items that don't add up).
  -> add your own semantic checks, and on failure RETRY with the SPECIFIC error.
- Missing info -> null (field must be nullable), never an invented value.
  Missing lists -> [] (empty list), not null.
- Enums get an "other" value + a free-text detail field, so odd inputs aren't forced
  into a wrong category.
- Retry only fixes things that are IN the document. If the data isn't there,
  retrying won't create it - return null / route to a human instead.

API NOTE: older material (and the exam) uses forced tool_choice
({"type": "tool", "name": ...}) to force JSON. On the newest models (e.g. Claude Opus 5.5)
forced tool_choice returns an error; use structured outputs (`output_config.format`) or
`strict: true` tools instead. Same principle: let the API enforce the schema.
"""
import json

from .llm import MODEL

INVOICE_SCHEMA = {
    "type": "object",
    "properties": {
        "invoice_number": {"type": "string"},
        "vendor": {"type": "string"},
        "invoice_date": {"anyOf": [{"type": "string"}, {"type": "null"}],
                         "description": "YYYY-MM-DD, or null if not in the document"},
        "po_number": {"anyOf": [{"type": "string"}, {"type": "null"}],
                      "description": "null if the document has no PO number - never guess"},
        "category": {"type": "string", "enum": ["hardware", "software", "services", "other"]},
        "category_detail": {"anyOf": [{"type": "string"}, {"type": "null"}],
                            "description": "required when category is 'other'"},
        "line_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"description": {"type": "string"}, "amount": {"type": "number"}},
                "required": ["description", "amount"],
                "additionalProperties": False,
            },
        },
        "stated_total": {"type": "number"},
    },
    "required": ["invoice_number", "vendor", "invoice_date", "po_number", "category",
                 "category_detail", "line_items", "stated_total"],
    "additionalProperties": False,
}

SYSTEM = (
    "Extract invoice data. Use null for any field not present in the document; never infer "
    "or invent values. If the category doesn't fit, use 'other' and explain in category_detail."
)


def validate(data: dict) -> list[str]:
    """Semantic checks the schema can't express."""
    problems = []
    total = round(sum(i["amount"] for i in data["line_items"]), 2)
    if abs(total - data["stated_total"]) > 0.01:
        problems.append(f"line_items sum to {total} but stated_total is {data['stated_total']}; "
                        "re-read the line items and the total in the document")
    if data["category"] == "other" and not data["category_detail"]:
        problems.append("category is 'other' but category_detail is empty")
    return problems


def extract(client, document: str, *, log=print, max_attempts: int = 3) -> dict | None:
    messages = [{"role": "user", "content": f"<document>\n{document}\n</document>"}]
    for attempt in range(1, max_attempts + 1):
        resp = client.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM,
            output_config={"format": {"type": "json_schema", "schema": INVOICE_SCHEMA}},
            messages=messages,
        )
        raw = next(b.text for b in resp.content if b.type == "text")
        data = json.loads(raw)
        problems = validate(data)
        log(f"    attempt {attempt}: {json.dumps(data)[:150]}...")
        if not problems:
            log("    validation: OK")
            return data
        log(f"    validation FAILED: {problems}")
        # Retry WITH the specific error (not just "try again").
        messages += [
            {"role": "assistant", "content": raw},
            {"role": "user", "content": "Your extraction failed validation:\n- " + "\n- ".join(problems)
             + "\nFix only these problems, using the document. Return the full JSON again."},
        ]
    log("    giving up -> route this document to human review")
    return None
