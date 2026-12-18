"""Multi-agent: a coordinator with specialised subagents (hub-and-spoke).

EXAM LINK (D1 1.2-1.3, D5 5.3-5.4):
- Subagents do NOT inherit the coordinator's conversation. Pass everything they need
  EXPLICITLY in their prompt (task, scope, constraints, output format).
- Each subagent gets only the tools its role needs (fewer tool definitions = less context,
  better tool choice).
- Independent subtasks run IN PARALLEL (in Claude Code / Agent SDK: several Task/Agent
  tool calls in one response; here: a thread pool).
- All communication goes through the coordinator (no subagent-to-subagent chatter).
- A failed subagent returns a STRUCTURED error with partial results - the coordinator
  continues and reports the coverage gap instead of failing silently or crashing.
- Findings keep provenance (claim + source + date) so the final report stays traceable.
"""
import json
from concurrent.futures import ThreadPoolExecutor

from .llm import MODEL, live_available

SUBAGENTS = {
    "market_size":  {"system": "You research market size. Return JSON findings with claim, source, date.", "tools": ["web_search"]},
    "competitors":  {"system": "You research competitors. Return JSON findings with claim, source, date.", "tools": ["web_search"]},
    "regulation":   {"system": "You research regulation. Return JSON findings with claim, source, date.", "tools": ["legal_db"]},
}

# Offline stand-in results (one subagent fails on purpose).
_FAKE = {
    "market_size": {"status": "ok", "findings": [
        {"claim": "EV charging market ~$30B in 2025", "source": "Industry report A", "date": "2025-03"},
        {"claim": "EV charging market ~$26B in 2025", "source": "Gov statistics B", "date": "2025-06"}]},
    "competitors": {"status": "ok", "findings": [
        {"claim": "Top 3 vendors hold ~45% share", "source": "Analyst note C", "date": "2025-05"}]},
    "regulation": {"status": "error", "errorCategory": "transient", "isRetryable": True,
                   "message": "legal_db timed out after 3 retries", "partial_findings": []},
}


def run_subagent(client, name: str, task: str) -> dict:
    spec = SUBAGENTS[name]
    # Explicit context: the subagent sees ONLY this prompt - not the coordinator history.
    prompt = (f"Task: {task}\nScope: only your specialty ({name}).\n"
              "Output: JSON {\"status\": \"ok\", \"findings\": [{\"claim\", \"source\", \"date\"}]}.\n"
              "If you cannot finish, return {\"status\": \"error\", \"message\": ..., \"partial_findings\": [...]}.")
    if not live_available():
        return {"agent": name, **_FAKE[name]}
    try:
        resp = client.messages.create(model=MODEL, max_tokens=16000, system=spec["system"],
                                      messages=[{"role": "user", "content": prompt}])
        text = next(b.text for b in resp.content if b.type == "text")
        return {"agent": name, **json.loads(text[text.find("{"): text.rfind("}") + 1])}
    except Exception as exc:                       # structured error, never a silent failure
        return {"agent": name, "status": "error", "errorCategory": "unknown",
                "isRetryable": False, "message": str(exc), "partial_findings": []}


def coordinate(client, question: str, *, log=print) -> dict:
    log(f"    coordinator: decomposing '{question}' into {list(SUBAGENTS)}")
    with ThreadPoolExecutor() as pool:            # independent subtasks -> parallel
        results = list(pool.map(lambda n: run_subagent(client, n, question), SUBAGENTS))

    findings, gaps = [], []
    for r in results:
        if r["status"] == "ok":
            log(f"    {r['agent']:<12} ok, {len(r['findings'])} finding(s)")
            findings += [{**f, "agent": r["agent"]} for f in r["findings"]]
        else:
            log(f"    {r['agent']:<12} ERROR ({r.get('errorCategory')}, retryable={r.get('isRetryable')}): {r['message']}")
            gaps.append({"area": r["agent"], "reason": r["message"]})
            findings += r.get("partial_findings", [])

    report = {
        "question": question,
        "findings": findings,                     # each keeps claim + source + date
        "coverage_gaps": gaps,                    # reported, not hidden
        "note": "Conflicting figures are shown side by side with their sources, not averaged.",
    }
    return report
