# CCA-F in 1 Day — Quick Preparation Guide

> **Goal for today:** learn the ~70 ideas that answer almost every question, practise them on all 6 scenarios, take one full mock, fix mistakes, sleep.
> Use with: `mocks/CCAF_Mock_Test_1.html` (Mock 1) and `mocks/CCAF_Mock_Test_2.html` (Mock 2): foundation level; `mocks/CCAF_Mock_Test_3.html`, `_4.html`, `_5.html` (Mocks 3–5): exam standard; `mocks/CCAF_Final_Mock.html` (Final Mock, exam mode only; 60 Q each). Ready when you score **80%+ on every mock**.
> **New to AI, agents or APIs?** Read `CCAF_Prerequisites.md` first (about 1.5–2 hours, the day before). It explains every concept this guide assumes.

---

## ⏱️ The 1-day schedule (~11 hours of work)

| Time block | Hours | Do this | Section |
|---|---|---|---|
| Block 1 | 0:30 | Read **The 5 golden rules** and memorize them | §1 |
| Block 2 | 3:00 | **MUST-KNOW** list, domain by domain (D1 → D2 → D3 → D4 → D5) | §2 |
| Block 3 | 1:30 | **The 6 scenario cards** — for each, cover the answers and guess first | §4 |
| Break | 0:30 | Walk, eat, no screens | |
| Block 4 | 2:15 | **Mock 1, Exam mode** (60 Q / 120 min, no notes). Next day: Mock 2, then Mocks 3–5 | mocks/ |
| Block 5 | 1:30 | Review every wrong answer, write the *principle missed* in your own notes | Your notes |
| Block 6 | 1:00 | Re-read **SHOULD-KNOW** for your 2 weakest domains + **Trap table** | §3, §5 |
| Block 7 | 0:30 | Re-try only the questions you got wrong (Practice mode). Take the Final Mock last, once | mocks/ |
| Last | 0:15 | **Night-before list**, then sleep | §7 |

> If you're short on time, never skip Blocks 1, 2, 4 and 5. Blocks 3 and 6 are where you save time if needed.

**Exam facts:** 60 questions · 120 min · 4 of the 6 scenarios (~15 questions each) · pass = 720 on a 100–1000 scale · weights: D1 Agentic 27%, D2 Tool/MCP 18%, D3 Claude Code 20%, D4 Prompt 20%, D5 Context 15% · fee $125 · valid 12 months · result pass/fail · exam code **CCAR-F** (guide v1.2, effective Dec 2026) · scenario-based multiple choice, single best answer (never leave one blank) · criterion-referenced; score report adds % correct per domain · retakes after 14/30/90 days, max 4 per 12 months · cancel ≥1h (online) / ≥48h (test center) before.

---

## §1. The 5 golden rules (they answer ~half the exam)

| # | Rule | Memory hook |
|---|---|---|
| 1 | **MUST happen → code** (hooks, schemas, gates, permissions). **SHOULD happen → prompt.** | 🏦 A vault has a **lock**, not a "please don't" sign. |
| 2 | **Subagents know nothing** you don't pass them. Give a full brief. | 👷 A contractor needs a written job sheet. |
| 3 | **Fix the root cause with the simplest structural change.** Not bigger models, not fine-tuning, not louder prompts. | 🔧 Fix the leak, don't buy a bigger bucket. |
| 4 | **Errors must say what happened and what to do.** "Failed" ≠ "empty". | 🩺 A doctor's report, not just "you're sick". |
| 5 | **Important facts must survive long sessions.** Keep a case-facts block; keep sources. | 🏥 The patient chart never gets summarized. |

---

## §2. MUST-KNOW (if you only learn this, learn this)

### D1 — Agentic Architecture & Orchestration (27%)
- [ ] **Official 1.1–1.7 extras:** tool results appended to history each loop · anti-patterns: parse text for "done", iteration cap as *primary* stop, "has text" = done · `allowedTools` must include **`"Task"`**; parallel = multiple Task calls in **one** response · **`AgentDefinition`** = description + system prompt + tool restrictions · coordinator routes **all** subagent communication and partitions scope to avoid duplication · **multi-concern request** → split into items, investigate in parallel with shared context, one unified answer · PostToolUse **normalizes** Unix/ISO 8601/status codes; interception hook blocks refund > $500 and **redirects to escalation**.### D1 — Agentic Architecture & Orchestration (27%)
- [ ] **Agent loop** is driven by `stop_reason`: `tool_use` → run tool, send `tool_result`, loop; `end_turn` → stop. Never stop by reading Claude's text.
- [ ] **Workflow vs agent:** fixed known steps → workflow (chain, route, parallel). Open-ended → agent.
- [ ] **Subagents have isolated context.** Coordinator passes: sub-question, known facts, constraints, output format (with sources).
- [ ] **Hub-and-spoke:** coordinator decomposes → parallel subagents → coordinator merges. Subagents don't talk to each other.
- [ ] **Missing coverage in final report = coordinator's decomposition problem.**
- [ ] **Hooks:** `PreToolUse` = block/allow before a tool runs (limits, verification). `PostToolUse` = clean/trim/normalize the result.
- [ ] **Escalate** on: explicit request for a human (**immediately**, no investigation first), policy gap/exception (policy silent or ambiguous), no progress. **Not** on sentiment or self-rated confidence. Frustrated but not asking → acknowledge + offer to resolve; escalate if they reiterate. Multiple customer matches → ask for more identifiers. Calibrate escalation with **explicit criteria + few-shot examples** in the system prompt.
- [ ] **Handoff** = structured summary (ID, issue, what was tried, next step), not the raw transcript.
- [ ] **Enforcement ladder:** rule **inside the tool** (if you own it) > hook > orchestrator code after the loop (guarantees an outcome however the loop ends) > prompt.
- [ ] **Subagent brief** = goal + context + constraints + quality criteria + output format. Not a step-by-step script, not a vague one-liner. Don't spawn one for small tasks the coordinator can do.
- [ ] **Pass prior findings directly in the next agent's prompt** (not a shared store, not "fetch the other agent's history").
- [ ] **Research gaps:** the analyst reports **structured gaps** → coordinator runs targeted searches → re-analyze until coverage is met.
- [ ] **Sessions:** few known changes → **resume + tell it which files changed**. Broadly stale → fresh + summary. Alternatives → fork (`fork_session`).
- [ ] **Crash recovery:** per-agent structured state exports + coordinator **manifest** injects relevant state.
- [ ] **Partial failure:** deliver what worked, say what didn't, never claim a failed step succeeded.
- [ ] **Escalation guarantee:** code that blocks the action **and triggers escalation** beats a tool error saying "please escalate" (that still relies on the model).
- [ ] **Context degrading mid-investigation** with several distinct open questions → hand each to a **subagent**; main agent coordinates.
- [ ] **Returning customer, old tool results stale** → new session + structured summary + fresh tool calls (stale results in history mislead).

### D2 — Tool Design & MCP Integration (18%)
- [ ] **Official 2.x extras:** description = input formats + example queries + edge cases + boundaries · **system-prompt keywords** can create unintended tool associations · split generic tools (`analyze_document` → `extract_data_points` / `summarize_content` / `verify_claim_against_source`) · out-of-role tools get misused · **scoped cross-role tool** (`verify_fact` for simple checks; complex via coordinator) · constrained tools (`load_document` not `fetch_url`) · `"any"` guarantees a tool call · error fields `errorCategory` + `isRetryable` + description; business errors `retriable: false` + customer-friendly text · after local retries, propagate **structured context** (not generic "unavailable") · project `.mcp.json` vs user `~/.claude.json` · better MCP descriptions so the agent stops preferring Grep · Grep entry points → Read imports; wrapper modules → list exports, grep each.### D2 — Tool Design & MCP Integration (18%)
- [ ] **Tool descriptions** say *what, when to use, when not, inputs, returns*. Overlapping descriptions → wrong tool choice.
- [ ] **Structured error:** `isError` + category (transient / validation / permission / business) + retryable + message.
- [ ] **Few tools per agent** (≈4–5 relevant). Too many → worse selection.
- [ ] **Split read vs destructive tools**; destructive needs confirmation/approval. **Idempotency keys** stop double actions on retry.
- [ ] **MCP:** tools (model calls) · resources (app-provided read-only data) · prompts (user-invoked templates).
- [ ] `.mcp.json` = shared project servers; secrets via `${ENV_VAR}`. Personal servers in user config.
- [ ] **Glob** = find files by name pattern. **Grep** = search text inside files.
- [ ] **Who retries:** transient → **the tool retries internally** with backoff · validation → back to the agent immediately · permission/business → explain/escalate.
- [ ] **MCP errors:** unknown tool / malformed request → JSON-RPC protocol error · runtime failure **and invalid arguments** → `isError: true` result (current spec; lets the model self-correct).
- [ ] **Overlapping/minimal** tool descriptions → **first expand descriptions** (inputs, example queries, edge cases, when-vs-alternatives), then **rename**; merge only if same job. **Too many** tools → split across subagents or tool search (`defer_loading`).
- [ ] **Interface patterns:** one tool per operation · atomic check-and-act (race conditions) · cursor + total count for pages · return IDs + metadata · lookup → ID → action · description says where an ID must come from · rich structured results · `requires_review` + reasons computed in code.
- [ ] **Parameter descriptions** teach meaning; **schema/`strict`** guarantees shape.
- [ ] **Tool selection problem** → fix descriptions (server-side rejection is a safety net). **Business error retried endlessly** → `retryable: false` + customer-friendly message. Tool search beats a `find_and_execute` super-tool.
- [ ] **MCP:** all configured servers' tools available at once · resources as catalogs cut exploratory calls · use an **existing** server for Jira/GitHub etc.

### D3 — Claude Code Configuration & Workflows (20%)
- [ ] **v1.2 — choose the mechanism:** **preference → CLAUDE.md** · **prohibition → settings permission (deny) rule** · **must run every time → hook**. Permission rules and hooks are *enforced configuration*. CI controls: `--max-turns`, `--max-budget-usd`, `--system-prompt` (replace) vs `--append-system-prompt` (extend), **`REVIEW.md`** (review-only repo instructions).
- [ ] **Official 3.x extras:** skill frontmatter **`context: fork`** (isolate verbose output) · **`allowed-tools`** (restrict tools) · **`argument-hint`** (prompt for missing parameters) · personal skill variants in `~/.claude/skills/` **with different names** · `.claude/rules/` topic files (`testing.md`, `api-conventions.md`) replace a monolithic CLAUDE.md · plan mode to investigate, then direct execution to implement · `--json-schema` with `--output-format json` → inline PR comments · give CI the **existing test files** so it doesn't duplicate tests.### D3 — Claude Code Configuration & Workflows (20%)
- [ ] **CLAUDE.md:** project `./CLAUDE.md` = shared via git. User `~/.claude/CLAUDE.md` = only you. Managed/enterprise = org-wide.
- [ ] **`.claude/rules/`** with glob paths = rules for one file type across many folders.
- [ ] **Commands** (`.claude/commands/`) = saved prompts. **Skills** (`.claude/skills/x/SKILL.md`) = on-demand procedures. **Subagents** (`.claude/agents/`) = specialists with own context + tools.
- [ ] **Plan mode** for big/risky/multi-file; **direct** for small/clear.
- [ ] **CI:** `claude -p` (non-interactive) + `--output-format json`. Interactive in CI = hangs.
- [ ] **Independent reviewer:** a fresh session reviews better than the session that wrote the code.
- [ ] **CLI:** `--continue` = latest session · `--resume <name>` = specific session · `--append-system-prompt(-file)` adds (keeps defaults) vs `--system-prompt` replaces · `--bare` skips auto-discovery · `--max-turns` / `--max-budget-usd` = hard caps · `/memory` = first check when CLAUDE.md seems ignored.
- [ ] **Where context goes:** path-identifiable → `.claude/rules/` · only some packages, no path pattern → per-package CLAUDE.md `@imports` · one-off → `@file` in the prompt · Managed Code Review skip rules → `REVIEW.md`.
- [ ] **Iteration patterns:** unclear requirements → Claude **interviews you** · edge-case logic → **tests first**, share failures · stubborn bug → **one concrete input + expected output** · **interacting issues → all in one detailed message; independent issues → sequentially**. Use 2–3 concrete input/output examples when prose is misread.
- [ ] **Plan vs direct** depends on how clear and contained the change is (clear stack trace in one function = direct, even in unfamiliar code).
- [ ] **Guaranteed formatting/lint** on every edit → **PostToolUse hook, matcher `Edit|Write`, command runs the formatter**. Prompt-based hooks, skills, rules = not guaranteed.
- [ ] **Self-review fails** because the session keeps its own reasoning/assumptions → use an independent session.
- [ ] **Better generated tests** → testing standards, fixtures and good-vs-trivial test examples in CLAUDE.md (fix the input, not a filter pass).
- [ ] **Learn a subsystem:** Grep to find entry points → Read to follow imports (don't read everything upfront). Wrapper modules → list exported names, Grep each. Long sessions → **scratchpad file**. Edit's `old_string` not unique → Read + Write.

### D4 — Prompt Engineering & Structured Output (20%)
- [ ] **Official 4.x extras:** false positives destroy trust → **temporarily disable** the noisy category while fixing it · severity levels defined with **code examples** · **`detected_pattern`** field to study dismissed findings · `conflict_detected` boolean · semantic errors need code validation (**Pydantic**) · `"any"` when doc type unknown and several schemas exist · Batch API: **no multi-turn tool calling**, no latency SLA, polling, results matched by `custom_id` (ordering isn't an issue); official SLA example = **4-hour windows for a 30h SLA** · resubmit failures with fixes (chunk oversized docs) · independent reviewer beats self-review **and extended thinking**.### D4 — Prompt Engineering & Structured Output (20%)
- [ ] **Explicit criteria** ("report only X and Y, skip style") beat "be careful / be conservative".
- [ ] **Guaranteed JSON:** tool with `input_schema` + `tool_choice` forcing it.
- [ ] `tool_choice`: `auto` (may use a tool) · `any` (must use some tool) · `{"type":"tool","name":...}` (must use that tool) · `none`.
- [ ] **Nullable fields** stop invented values; **`"other"` + detail** stops forced wrong categories.
- [ ] **Schema = valid shape, not correct content.** Validate in code → retry with the **specific error** → cap retries → human.
- [ ] **Don't retry** when the info isn't in the document.
- [ ] **Batch API:** ~50% cheaper, up to 24h, `custom_id`, resubmit only failures. **Never** for blocking work (pre-merge checks, live chat).
- [ ] **Missing data:** single value → `null` · list with nothing → **`[]`** (not null) · ambiguous → `"unclear"` · no fit → `"other"` + detail · several legit values (amendments) → capture all with source + date · totals → `stated_total` + `calculated_total`, mismatch → human.
- [ ] **Explicit instruction** for listable checks · **few-shot** for inconsistent judgement / varied formats / recurring edge cases · **one general principle** instead of 30 if-then rules · arbitrary caps ("max 5 issues") = trap.
- [ ] **Split prompts per concern** when concerns interfere · **two stages** (find all → filter) for precision vs recall · **split input** when output hits `max_tokens` · format by content type (tables/prose/lists).
- [ ] **Ambiguity:** context makes it clear → state assumptions and proceed · truly ambiguous → **one** question · irreversible → confirm. Users abandoning due to friction → state assumptions + offer to adjust.
- [ ] **`tool_choice` sequencing:** force the specific tool on the **first** call, then `auto` for follow-ups. Tool order in the array doesn't matter.
- [ ] **Prefill** beats "never start with X" instructions for controlling the opening.
- [ ] **Batch math:** worst case = wait before submission + 24h must fit the SLA. Systematic errors → refine on a sample first; diverse errors → batch all, resubmit failures.

### D5 — Context Management & Reliability (15%)
- [ ] **v1.2:** sliding windows over history and retrieved results (simple, but drop early facts → pair with case-facts/summary) · tool definitions consume context.
- [ ] **Official 5.x extras:** summaries lose **customer-stated expectations** too · key-findings summary **first** + section headers · upstream agents return structured data when downstream context is small · **coverage annotations** (well-supported vs gaps) in synthesis · analysis keeps conflicting values annotated, coordinator reconciles · established vs contested sections · context degradation = "typical patterns" answers → scratchpad, subagents, phase summaries, **`/compact`** · **stratified random sampling** of high-confidence items · field-level confidence **calibrated on labeled validation sets** (raw self-confidence still bad for escalation).### D5 — Context Management & Reliability (15%)
- [ ] **Case-facts block:** IDs, amounts, decisions kept in every request; summaries lose exact numbers.
- [ ] **Lost in the middle:** key info at the start or end, with headings.
- [ ] **Trim tool output** to needed fields before it fills the context.
- [ ] **Subagent failure:** report what failed, what was tried, partial results. No silent empties, no full crash.
- [ ] **Provenance:** keep claim → source. Conflicting sources → show both with source + date.
- [ ] **Human review** for low-confidence / high-stakes; measure accuracy **per document type**, not only overall.
- [ ] **Messages API is stateless:** resend `system` + full `messages` every call; no `session_id`. "Forgets after 3 turns" = history not passed.
- [ ] **Drift in long chats:** reminders in user turns · version prompts per conversation · live external state goes in the system prompt.
- [ ] **Budget:** summarize old turns, keep recent verbatim · RAG sliding window · chunk → extract → merge long docs · tool definitions count toward the context.
- [ ] **Provenance across agents:** source metadata as **structured fields**, separate from content.
- [ ] **Drift** comes from conversation content (assistant's generic replies become the pattern), not a per-turn fade. **Hybrid** (summary + recent verbatim) beats a summarizer call every turn.
- [ ] **Precise details lost to summaries** (stats, sample sizes) → structured key-facts store.
- [ ] **Near-limit failures** where the numbers add up close to the window → total budget incl. tool definitions. Well below the limit → effective attention / lost in the middle.
- [ ] Two options both look right? → **Quick Guide §10 tie-breakers.**

---

## §3. SHOULD-KNOW (good marks, second priority)

| Domain | Should-know items |
|---|---|
| D1 | Iteration cap as a backstop · resume (same valid work) vs fork (try alternatives) vs fresh start + summary (stale context) · decompose by meaning, not by page count · coordinator iterates: check gaps, send follow-up subagents · Agent SDK: coordinator needs the subagent-spawning tool (Task, called Agent in newer versions) in its allowed tools |
| D2 | Prefer specific tools over a generic `run_sql` · read-only tool sets for review agents · stdio (local) vs HTTP (remote) MCP transports · "no results" is a valid answer, a timeout is an error |
| D3 | Keep CLAUDE.md lean (long files get ignored) · `@file` imports to modularize · skills with heavy output → forked/isolated context · settings: `.claude/settings.json` (shared) vs `settings.local.json` (personal) · deny rules / hooks to protect files like `.env` · Explore subagent to read a big codebase without bloating context · per-file + cross-file review passes for large PRs |
| D4 | Few-shot: 2–4 varied examples, show reasoning, cover edge cases · XML tags to separate instructions/data/examples · give reviewers prior findings so re-runs don't duplicate comments · prompt caching: big stable prefix first, changing content after |
| D5 | Retries with backoff for transient errors · circuit breaker for a failing dependency · loop detection (same call repeated) · sample-check auto-approved items · effective context is shorter than the advertised window |

---

## §4. The 6 scenario cards

> **How to use:** read the story, cover the right column, guess the answer, then check.

### 🎧 S1 — Customer Support Resolution Agent
*Agent SDK + MCP tools `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`; returns, billing disputes, account issues; target 80%+ first-contact resolution.*

| If the question says… | The answer is… |
|---|---|
| Refund issued before identity verified (sometimes) | **Code gate / PreToolUse hook** blocking refund until verified |
| Refunds over a limit slip through | **Hook enforcing the limit**, not prompt wording |
| Agent invents order numbers | **Real lookup tool**; validate IDs against the system |
| "I want a human" | **Escalate now** with a structured handoff |
| Agent says "no orders" when DB was down | **Structured error**, distinct from an empty result |
| Wrong amounts after 30+ turns | **Case-facts block** in every request |
| Double refund after a network retry | **Idempotency key** |
| You own the refund tool; limit must hold | Enforce **inside the tool** (return `pending_approval`) |
| Agent ends without resolving or escalating | **Code after the loop** escalates with gathered context |
| Lookup times out, agent wastes turns retrying | **Tool retries transient errors internally** |
| Agent passes free-text names to the action tool | **Lookup → ID → action** |
| Chatbot forgets earlier turns | App must **resend full history** (stateless API) |
| "Change my order" and context shows which one | **State assumption, proceed** |

### 💻 S2 — Code Generation with Claude Code
*Developers use Claude Code on a large codebase.*

| If the question says… | The answer is… |
|---|---|
| Teammate's Claude ignores a team rule | Rule is in **user** CLAUDE.md → move to **project** CLAUDE.md |
| Rule needed for all test files in many folders | **`.claude/rules/`** with a glob |
| Big migration across many files | **Plan mode** first |
| Need to understand a huge codebase | **Explore subagent** returns a summary |
| Old function names after heavy refactor | **Fresh session + summary**, not resume |
| Want to try two approaches | **Fork** the session |
| Tests must pass before Claude says "done" | **Hook** that runs tests and blocks completion |
| Only 3 known files changed since last session | **Resume + tell it which files changed** |
| Return to a specific named session | `--resume <name>` (latest only → `--continue`) |
| CLAUDE.md rules seem ignored | `/memory` to check what's loaded |
| Requirements fuzzy | Have Claude **interview you** first |
| Edge-case logic | **Tests first**, share failures |
| Stack trace points to one function | **Direct execution** |
| Edit fails: `old_string` not unique | **Read + Write** |

### 🔬 S3 — Multi-Agent Research System
*Coordinator → web search, document analysis, synthesis, report generation subagents → cited report.*

| If the question says… | The answer is… |
|---|---|
| Subagent results are generic / miss known facts | Coordinator didn't **pass context** in the brief |
| Report misses whole subtopics | **Decomposition** fault in the coordinator |
| Report contains claims no subagent found | Synthesizer must use **only sourced subagent findings** |
| One subagent timed out | Return **structured failure + partial results**; coordinator notes gap / retries |
| Sources disagree | **Show both**, with source and date |
| Too slow | Run independent subagents **in parallel** |
| Subagent has 20 tools, picks badly | **Scope tools** to its job |
| Synthesis agent says "no findings provided" | Coordinator didn't put prior outputs **in its prompt** |
| Analyst notices missing info after search finished | **Structured gaps → coordinator → targeted search → re-analyze** |
| Same metric, different years flagged as conflict | Subagents include **dates** in structured output |
| Pipeline crashed midway | **State exports + manifest** |
| Citations lost between agents | Sources as **structured fields** |
| Report forces numbers into prose | **Format by content type** |

### 🛠️ S4 — Developer Productivity with Claude
*Agent SDK tool for engineers: explore unfamiliar codebases, legacy systems, boilerplate, repetitive tasks; built-in tools (Read, Write, Edit, Bash, Grep, Glob) + MCP servers. Also tests Claude Code team setup (commands, skills, MCP config).*

| If the question says… | The answer is… |
|---|---|
| Team-shared `/review` command | **`.claude/commands/review.md`** in the repo |
| Shared MCP server, personal tokens | **`.mcp.json`** + **`${ENV_VAR}`** |
| MCP server only you use | **User-scope** config |
| Occasional multi-step procedure (release notes) | **Skill** |
| Always-on team conventions | **CLAUDE.md** |
| Review agent must not edit files | **Read-only tools** (Read, Grep, Glob) |
| Never edit `.env`, for everyone | **Deny rule / hook** in shared settings |
| Team needs Jira/GitHub access | **Existing MCP server** in `.mcp.json` |
| Agent makes many calls to discover what exists | Expose an **MCP resource** catalog |
| Rule for files a glob can match | **`.claude/rules/`** |
| Standards only some packages need, no glob fits | Per-package **CLAUDE.md `@imports`** |
| One-off task using example files | **`@file` in the prompt** |
| Two similar tools confuse Claude | **Expand descriptions** first; rename; merge only if same job |

### 🔁 S5 — Claude Code for Continuous Integration (CI/CD)
*Automated reviews, test generation, PR feedback; actionable feedback, minimal false positives.*

| If the question says… | The answer is… |
|---|---|
| Pipeline hangs | **`claude -p`** |
| Pipeline must parse results | **`--output-format json`** (+ schema) |
| Same session wrote and reviewed the code | **Independent review session** |
| Large PR, shallow review | **Per-file + cross-file passes** |
| Duplicate comments on re-runs | Pass **prior findings**; report only new/unresolved |
| Too many style nits | **Explicit criteria** + examples |
| Use Batch API for pre-merge check? | **No** (up to 24h). Batch only for nightly/non-blocking |
| Add team instructions without losing defaults | `--append-system-prompt(-file)` |
| Reproducible CI run, no auto-loaded config | `--bare` + load what you need explicitly |
| Cap a runaway CI run | `--max-turns` / `--max-budget-usd` |
| Huge PR review truncated at `max_tokens` | **Split input**, merge findings |
| Security vs style concerns interfere | **Separate prompt per concern** |
| Need high recall *and* low noise | **Two stages**: find all → filter |
| Managed (GitHub App) review skip rules | **`REVIEW.md`** |

### 📄 S6 — Structured Data Extraction
*Thousands of documents → JSON.*

| If the question says… | The answer is… |
|---|---|
| Broken / missing JSON | **Tool + `input_schema` + forced `tool_choice`** |
| Invented values for missing fields | **Nullable fields** + "null if absent" |
| Categories forced into wrong bucket | **`"other"` + detail field** |
| Totals don't add up | **Code validation + retry with specific error** |
| Retry keeps failing on absent info | **Stop**, return null / human review |
| 50k docs, cheap, not urgent | **Batch API** + `custom_id`; resubmit failures only |
| Good overall accuracy, one doc type bad | **Per-type accuracy**; route that type to humans |
| "No known allergies" | **`[]`**, not null |
| Original + amended value | Capture **both** with source + date |
| Totals mismatch | `stated_total` vs `calculated_total` → human |
| Same field, many formats across docs | **Varied few-shot examples** |
| Long doc, facts scattered | **Chunk → extract → merge** |
| 30h SLA with batch | Submit often enough that wait + 24h fits |

---

## §5. Trap table — wrong answers that look right

| ❌ Looks right | ✅ Why it's wrong |
|---|---|
| "Strengthen the system prompt" for a hard rule | Prompts are probabilistic → use code |
| "Escalate when Claude's confidence < 0.7" | Self-rated confidence isn't reliable |
| "Escalate when the customer sounds angry" | Escalate on request / policy / no progress |
| "Use a bigger context window" | Doesn't stop summary loss or lost-in-the-middle |
| "Subagents can read the coordinator's history" | They can't |
| "Give the agent all tools for flexibility" | Worse tool selection, less safe |
| "Return an empty list on error" | Hides failures; return a structured error |
| "Retry until it works" | Missing info never appears; cap retries |
| "Batch API for the pre-merge check" | Too slow for blocking work |
| "Run Claude interactively in CI" | Hangs; use `-p` |
| "Fine-tune the model" | Almost never the right answer here |
| "Put the team rule in my personal CLAUDE.md" | Not shared with the team |
| "Hook sets a flag" when you own the tool | Rule **inside the tool** is stronger |
| "List field nullable" | Lists → `[]` |
| "Always fresh session after changes" | Few known changes → resume + tell what changed |
| "Agent should retry timeouts" | Tool retries transient errors itself |
| "Split overlapping tools across agents" | Overlap → descriptions / rename first |
| "if/then conditionals in one schema" | One tool per operation |
| "Store session_id so Claude remembers" | Stateless API → resend history |
| "Ask several clarifying questions" | Assume + state, or ONE question |
| "Step-by-step script for subagents" | Goal + criteria + context + format |
| "`--system-prompt` for team rules" | `--append-system-prompt` |
| "Raise max_tokens" | Split the input |
| "Confidence field stops invention" | Nullable / `[]` / `"unclear"` do |
| "Build a custom Jira MCP server" | Use the existing one |
| "Put 'never edit .env' in CLAUDE.md" | Prohibition → settings **deny rule** (CLAUDE.md is only guidance) |
| "A deny rule to make tests run before finishing" | Must-run action → **hook** |

---

## §6. How to answer in the exam

1. Name the problem in one word: **safety · reliability · accuracy · cost · speed · context**.
2. Cross out: prompt-only fixes for hard rules, "bigger model", "more complexity", anything that doesn't touch the root cause.
3. Pick the **simplest structural** fix.
4. Every question is single-answer (1 correct + 3 plausible distractors) and must be answered before advancing — never leave a blank.
5. ~2 min per question. Stuck 2.5 min → flag → move on.

---

## §6b. Official scope check

**Out of scope (official):** fine-tuning · API auth/billing · hosting MCP servers · model internals/RLHF · embeddings/vector DBs · computer use · vision · streaming · rate limits & **pricing calculations** · OAuth · cloud configs · benchmarks · prompt-caching details · tokenization. Don't study these.

**Official sample-question lessons:** prerequisite gate (not prompt) · expand tool descriptions first · explicit escalation criteria + few-shot · `.claude/commands/` · plan mode for microservices · `.claude/rules/` globs for scattered tests · narrow decomposition · structured error context · scoped `verify_fact` · `-p` · batch only the overnight job · per-file + cross-file review. Full table: Quick Guide §12.5.

---

## §7. Night-before list (read once, then sleep)

1. MUST → code; SHOULD → prompt.
2. Loop on `stop_reason`.
3. Subagents = contractors → full brief.
4. Missing topics = bad decomposition.
5. Escalate: request / policy / no progress.
6. Project CLAUDE.md shared; user CLAUDE.md personal; rules folder for globs.
7. Plan mode big; direct small.
8. CI = `-p` + JSON output + fresh reviewer.
9. Tool + schema + `tool_choice`; nullable; "other".
10. Validate in code; retry with specific error; don't retry missing info.
11. Batch = cheap, slow, `custom_id`, never blocking.
12. Tool descriptions say WHEN. Split read vs destroy. Idempotency keys.
13. Errors: category + retryable; empty ≠ failed.
14. MCP: tools / resources / prompts. `.mcp.json` + `${ENV}`.
15. Glob = names; Grep = text.
16. Case-facts block; key info top/bottom; trim tool output.
17. Keep sources; show conflicts; report partial results.
18. Inside tool > hook > after-loop code > prompt.
19. Similar tools → better descriptions/rename first; overload → split. One tool per operation; atomic; IDs.
20. Tool retries transient; agent fixes validation. Unknown tool = JSON-RPC error; runtime/bad args = `isError`.
21. `null` single · `[]` list · `"unclear"` · all amendments · stated vs calculated.
22. Explicit for listable checks; few-shot for judgement; principle over if-thens.
23. Split prompts per concern; find-then-filter; split input on `max_tokens`.
24. Ambiguity: assume + state + proceed, or ONE question.
25. Stateless API: resend everything; reminders fight drift.
26. Summarize old, keep recent; chunk long docs; tool defs use context.
27. Resume + changed files vs fresh + summary. `--continue` / `--resume <name>`.
28. `--append-system-prompt`, `--bare`, `--max-turns`, `--max-budget-usd`, `/memory`.
29. rules (glob) · package `@imports` · `@file` (one-off) · `REVIEW.md`.
30. Brief = goal + context + criteria + format; structured gaps; state manifest.

**Practical checks:** government ID · Pearson login works · proctoring software tested · webcam + mic · quiet room, clear desk · start 30 min early.

Good luck! 🍀
