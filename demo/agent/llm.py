"""LLM client factory: real Anthropic client (live) or a scripted fake (offline).

EXAM LINK: nothing here is exam content - it only lets the demo run without an API key.
The fake returns objects shaped exactly like the real SDK response
(response.stop_reason, response.content[*].type / .text / .id / .name / .input),
so the agent loop code is identical in both modes.
"""
import itertools
import os
from types import SimpleNamespace as NS

# Default model for live mode. Override with DEMO_MODEL=... if you want.
MODEL = os.environ.get("DEMO_MODEL", "claude-opus-5-5")

_ids = itertools.count(1)


def live_available() -> bool:
    """Live mode needs the `anthropic` package and credentials.

    Credentials: `ant auth login` (browser sign-in, then set DEMO_LIVE=1)
    or an ANTHROPIC_API_KEY environment variable.
    Force offline with DEMO_OFFLINE=1.
    """
    if os.environ.get("DEMO_OFFLINE") == "1":
        return False
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("DEMO_LIVE") == "1")


def get_client(script=None):
    """Return a real client in live mode, else a ScriptedClient playing `script`."""
    if live_available():
        import anthropic
        return anthropic.Anthropic()
    return ScriptedClient(script or [])


# ---------- helpers to build fake responses that look like the real SDK ----------

def text(t):
    return NS(type="text", text=t)


def tool_use(name, input_):
    return NS(type="tool_use", id=f"toolu_demo_{next(_ids)}", name=name, input=input_)


def response(*blocks, stop_reason=None):
    if stop_reason is None:
        stop_reason = "tool_use" if any(b.type == "tool_use" for b in blocks) else "end_turn"
    return NS(stop_reason=stop_reason, content=list(blocks))


class ScriptedClient:
    """Plays back a list of fake responses. An item may be a callable that receives
    the request kwargs (so a scripted step can react to the last tool_result)."""

    def __init__(self, script):
        self._script = list(script)
        self.messages = self  # so client.messages.create(...) works

    def create(self, **kwargs):
        if not self._script:
            return response(text("(script finished)"))
        step = self._script.pop(0)
        return step(kwargs) if callable(step) else step


def last_tool_results(kwargs):
    """Return the tool_result blocks from the last user message of a request."""
    msgs = kwargs.get("messages", [])
    if not msgs or not isinstance(msgs[-1]["content"], list):
        return []
    return [b for b in msgs[-1]["content"] if isinstance(b, dict) and b.get("type") == "tool_result"]
