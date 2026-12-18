# The same ideas in the Claude Agent SDK (sketch)

The demo in `agent/` builds everything by hand on the Messages API so you can see the
mechanics. The **Claude Agent SDK** (Claude Code as a library) gives you the loop, the
built-in tools, hooks, subagents and permissions ready-made. The exam asks about these names.

> This is an **illustrative sketch, not run by the demo**. Check exact names against the
> official docs before using it: https://code.claude.com/docs/en/agent-sdk

```python
from claude_agent_sdk import query, ClaudeAgentOptions, AgentDefinition, HookMatcher

# PreToolUse hook: deterministic rule, runs before every matching tool call
async def block_big_refunds(input_data, tool_use_id, context):
    args = input_data["tool_input"]
    if args.get("amount_usd", 0) > 500:
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "Over $500: escalate to a human instead.",
        }}
    return {}

options = ClaudeAgentOptions(
    system_prompt="You coordinate research. Delegate subtopics to subagents in parallel.",
    # The coordinator can only spawn subagents if the Task tool is allowed
    # (renamed "Agent" in newer versions; the exam says "Task").
    allowed_tools=["Task", "Read", "Grep", "Glob", "mcp__support__process_refund"],
    agents={
        "web-researcher": AgentDefinition(
            description="Searches the web for one subtopic and returns findings with sources.",
            prompt="Return claim, source URL and date for every finding.",
            tools=["WebSearch", "WebFetch"],      # least privilege per role
        ),
        "doc-analyst": AgentDefinition(
            description="Reads provided documents and extracts key facts.",
            prompt="Quote exact figures; never estimate.",
            tools=["Read", "Grep"],
        ),
    },
    hooks={"PreToolUse": [HookMatcher(matcher="mcp__support__process_refund", hooks=[block_big_refunds])]},
    max_turns=20,
)

async for message in query(prompt="Research EV charging market entry for 2027", options=options):
    print(message)
```

| Concept (exam) | Hand-built demo | Agent SDK / Claude Code |
|---|---|---|
| Agentic loop on `stop_reason` | `agent/loop.py` | built in (`query`) |
| Hooks | `agent/hooks.py` | `hooks={"PreToolUse": [...]}` / `.claude/settings.json` |
| Subagents with explicit context | `agent/coordinator.py` | `agents={...: AgentDefinition(...)}` + `Task` in `allowed_tools` |
| Parallel subagents | thread pool | several Task calls in **one** response |
| Turn cap | `MAX_AGENT_TURNS` | `max_turns` / `--max-turns` |
| Tool restriction | per-subagent tool list | `tools=[...]` on AgentDefinition, `disallowed_tools` |
| Resume a session | n/a | `resume=<session_id>` / `claude --resume`; `fork_session` to branch |
