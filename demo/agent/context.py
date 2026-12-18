"""Context management: a persistent case-facts block + a pair-safe sliding window.

EXAM LINK (D5 5.1 incl. v1.2 sliding windows):
- Summaries and sliding windows lose EXACT values (IDs, amounts, dates).
- So keep those in a small structured case-facts block that is re-sent with EVERY request,
  outside the trimmed history.
- A sliding window is cheap and simple, but on its own it silently drops early facts.
  Window + case-facts = small context AND exact facts.
"""


class CaseFacts:
    def __init__(self):
        self._facts: dict[str, str] = {}

    def set(self, key, value):
        self._facts[key] = str(value)

    def get(self, key):
        return self._facts.get(key)

    def render(self) -> str:
        if not self._facts:
            return ""
        lines = "\n".join(f"- {k}: {v}" for k, v in self._facts.items())
        return f"\n\n<case_facts>\n{lines}\n</case_facts>"


def sliding_window(messages: list, keep_last: int) -> list:
    """Keep only the last `keep_last` messages, but never split a tool_use/tool_result pair:
    the window must start at a plain user text message (not at a tool_result)."""
    if len(messages) <= keep_last:
        return messages
    start = len(messages) - keep_last
    while start < len(messages):
        m = messages[start]
        if m["role"] == "user" and isinstance(m["content"], str):
            return messages[start:]
        start += 1
    return messages[-1:]
