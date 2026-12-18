# CCA-F learning demo: a support agent you can run and read

This folder turns the exam concepts into working code and real config files.
Every file starts with an **EXAM LINK** comment naming the domain and task it teaches.

## Run it (2 minutes, no API key)

```bash
cd demo
python run_demo.py          # all 9 scenarios, offline
python run_demo.py 2 8      # just scenarios 2 and 8
```

**Offline mode** (default): a scripted "fake Claude" makes the decisions, but everything
else is real: the loop, hooks, tool errors, case facts, validation, coordinator.
That way you can watch each mechanism fire, every time, at no cost.

**Live mode** (optional): the real model decides each step.
```bash
pip install -r requirements.txt
ant auth login      # browser sign-in, then:  set DEMO_LIVE=1   (or set ANTHROPIC_API_KEY)
python run_demo.py
```
The live model may take a different path than the script, but the **hooks still enforce
the rules**. That is the main lesson: code guarantees the outcome, prompts only guide it.
(If Claude Code warns that its own `/login` is expiring, run `/login` first.)

## What each scenario teaches

| # | Scenario | Exam lesson | Domain |
|---|---|---|---|
| 1 | Verify, look up, refund | Loop on `stop_reason` (`tool_use` -> continue, `end_turn` -> stop) | D1 1.1 |
| 2 | $750 refund | PreToolUse hook **blocks** it; agent escalates with a structured handoff | D1 1.5, D5 5.2 |
| 3 | Refund before verification | Prerequisite gate in code, not only in the prompt | D1 1.4 |
| 4 | Order service timeout | Structured error (`errorCategory`, `isRetryable`) -> agent retries | D2 2.2 |
| 5 | "Get me a person" | Explicit request -> escalate **immediately** | D5 5.2 |
| 6 | Runaway loop | Turn cap + orchestrator guarantees an outcome | D1 1.1, D3 3.6 |
| 7 | Long chat | Sliding window + case-facts block (exact facts survive) | D5 5.1 (v1.2) |
| 8 | Invoice extraction | Schema = shape, not truth; nullable fields; enum + "other"; retry with the specific error | D4 4.3-4.5 |
| 9 | Research coordinator | Explicit context to subagents, parallel, structured failure, coverage gaps, provenance | D1 1.2-1.3, D5 5.3-5.4 |

## File map

### `agent/`: building an agent yourself on the Claude API
| File | What to look at |
|---|---|
| [agent/loop.py](agent/loop.py) | **Start here.** The agentic loop, hooks around every tool call, turn cap |
| [agent/tools.py](agent/tools.py) | Tool descriptions (what/inputs/returns/when), `strict` schemas, structured errors, empty result is not an error |
| [agent/hooks.py](agent/hooks.py) | PreToolUse (block / prerequisite) and PostToolUse (normalise, trim, record facts) |
| [agent/policy.py](agent/policy.py) | Refund limit, explicit escalation criteria, few-shot examples |
| [agent/context.py](agent/context.py) | Case-facts block + sliding window that never splits tool_use/tool_result pairs |
| [agent/extraction.py](agent/extraction.py) | Structured outputs (`output_config.format`), semantic validation, validation-retry loop |
| [agent/coordinator.py](agent/coordinator.py) | Hub-and-spoke coordinator, parallel subagents, error propagation |
| [agent/llm.py](agent/llm.py) | Live client or offline fake (not exam content) |
| [AGENT_SDK_SKETCH.md](AGENT_SDK_SKETCH.md) | The same ideas in the Claude Agent SDK (`AgentDefinition`, `Task`, hooks) |

### `claude_code_config/`: configuring Claude Code for a team repo
Imagine this folder is the root of your repository.

| File | Mechanism | Use it for |
|---|---|---|
| [CLAUDE.md](claude_code_config/CLAUDE.md) | Memory / instructions | **Preferences** and conventions (guidance) |
| [.claude/settings.json](claude_code_config/.claude/settings.json) `permissions.deny` | Permission rules | **Prohibitions** ("never read .env", "never terraform apply"). Enforced |
| [.claude/settings.json](claude_code_config/.claude/settings.json) `hooks` | Hooks | **Actions that must run every time** (format after edit, tests before stop). Enforced |
| [.claude/hooks/](claude_code_config/.claude/hooks/) | Hook scripts | JSON on stdin; **exit 2 = block** (stderr goes to Claude) |
| [.claude/rules/testing.md](claude_code_config/.claude/rules/testing.md) | Path-scoped rule | Loads only for matching files (`paths:` globs) |
| [.claude/skills/release-notes/SKILL.md](claude_code_config/.claude/skills/release-notes/SKILL.md) | Skill | On-demand procedure; `allowed-tools`, `context: fork`, `argument-hint` |
| [.claude/commands/fix-issue.md](claude_code_config/.claude/commands/fix-issue.md) | Slash command | `/fix-issue 123`; `$ARGUMENTS` |
| [.claude/agents/code-reviewer.md](claude_code_config/.claude/agents/code-reviewer.md) | Subagent | Own context, read-only tools, independent review |
| [.mcp.json](claude_code_config/.mcp.json) | MCP servers (project scope) | Shared via git; secrets via `${VAR}` expansion |
| [REVIEW.md](claude_code_config/REVIEW.md) | Review instructions | What code review flags/skips, review only (v1.2) |
| [.github/workflows/claude-review.yml](claude_code_config/.github/workflows/claude-review.yml) | CI/CD | `-p`, `--output-format json`, `--json-schema`, `--max-turns`, `--max-budget-usd`, `--append-system-prompt` vs `--system-prompt` |

**The v1.2 rule in one line:** preference -> `CLAUDE.md` · prohibition -> settings **deny rule** · must run every time -> **hook**.

**Scopes** (who gets it):

| File | Who gets it | Shared via git? |
|---|---|---|
| `~/.claude/CLAUDE.md`, `~/.claude/settings.json`, `~/.claude/commands/`, `~/.claude/skills/`, `~/.claude.json` (user MCP) | Only you, every project | No |
| `CLAUDE.md`, `.claude/settings.json`, `.claude/commands/`, `.claude/skills/`, `.claude/agents/`, `.claude/rules/`, `.mcp.json` | The whole team | Yes |
| `CLAUDE.local.md`, `.claude/settings.local.json` | Only you, this project | No (gitignored) |

Notes on the JSON files (JSON has no comments):
- **settings.json**: `allow` only pre-approves (no prompt); `deny` always wins. Hook `matcher` is a tool-name pattern (`Edit|Write`).
- **.mcp.json**: Claude Code asks each user once to approve project servers. Never put real tokens in it; `${JIRA_TOKEN}` comes from each developer's environment. Prefer an existing MCP server over building your own.

## MCP tool errors (how a server reports failure)

```json
{ "content": [{ "type": "text", "text": "{\"errorCategory\":\"transient\",\"isRetryable\":true,\"message\":\"Jira timed out\"}" }],
  "isError": true }
```
- Tool **ran and failed**, or got **invalid arguments** -> a result with `isError: true` (Claude sees it and can recover).
- **Unknown tool** / **malformed request** -> a JSON-RPC protocol error.
- **No results** -> a normal success with an empty list (not an error).

## API note: forced `tool_choice`
The exam (and older docs) use `tool_choice: {"type": "tool", "name": ...}` or `{"type": "any"}`
to force a tool call or structured output. On the newest models (e.g. Claude Opus 5.5) forced
tool_choice returns an error, so this demo uses **structured outputs** (`output_config.format`)
and **`strict: true`** tools instead. The principle the exam tests is the same: let the API
enforce the schema rather than asking for JSON in the prompt.
For the exam, remember: `auto` = may answer in text; `any` = must call some tool;
`{"type":"tool","name":X}` = must call X.
