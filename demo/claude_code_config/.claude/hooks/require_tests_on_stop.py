"""Stop hook: Claude may not finish while tests fail.

Runs when Claude tries to end its turn. Exit code 2 = don't stop; stderr goes back to Claude
as the reason, so it keeps working. `stop_hook_active` is true when Claude is already
continuing because of this hook - we let it stop then, to avoid an endless loop.
EXAM LINK: "never report done while tests fail" -> hook (must run every time),
not a CLAUDE.md line and not a deny rule.
"""
import json
import subprocess
import sys

event = json.load(sys.stdin)
if event.get("stop_hook_active"):
    sys.exit(0)

result = subprocess.run(["pnpm", "test", "--silent"], capture_output=True, text=True)
if result.returncode != 0:
    print("Tests are failing - fix them before finishing:\n" + result.stdout[-2000:], file=sys.stderr)
    sys.exit(2)
sys.exit(0)
