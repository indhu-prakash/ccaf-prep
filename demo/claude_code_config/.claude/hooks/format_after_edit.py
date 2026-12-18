"""PostToolUse hook for Edit|Write: format every file Claude changes.

stdin example: {"hook_event_name": "PostToolUse", "tool_name": "Edit",
                "tool_input": {"file_path": "src/app.ts", ...}, "tool_response": {...}}
EXAM LINK (v1.2): "run the formatter on every change" is an action that must run EVERY time
-> hook, not a CLAUDE.md request (which Claude follows most, but not all, of the time).
"""
import json
import subprocess
import sys

event = json.load(sys.stdin)
path = event.get("tool_input", {}).get("file_path", "")
if path.endswith((".ts", ".tsx", ".js", ".json", ".md")):
    subprocess.run(["npx", "prettier", "--write", path], check=False)
sys.exit(0)
