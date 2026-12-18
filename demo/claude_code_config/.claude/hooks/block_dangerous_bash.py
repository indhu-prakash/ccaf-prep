"""PreToolUse hook for Bash: block destructive commands BEFORE they run.

How Claude Code calls a command hook:
  - The event is sent as JSON on stdin, e.g.
    {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "rm -rf /"}}
  - Exit code 0 = allow.  Exit code 2 = BLOCK; stderr is shown to Claude so it can adjust.
EXAM LINK: deterministic guarantee - unlike a CLAUDE.md line, Claude can't ignore this.
"""
import json
import re
import sys

BLOCKED = [r"\brm\s+-rf\s+/", r"\bDROP\s+TABLE\b", r"\bmkfs\b", r"curl[^|]*\|\s*(sh|bash)"]

event = json.load(sys.stdin)
command = event.get("tool_input", {}).get("command", "")
for pattern in BLOCKED:
    if re.search(pattern, command, re.IGNORECASE):
        print(f"Blocked by project hook: '{command}' matches a destructive pattern. "
              "Ask the user to run it manually if it is really needed.", file=sys.stderr)
        sys.exit(2)
sys.exit(0)
