# CCA-F Quick Guide — Claude Certified Architect, Foundations

> **Who this is for:** anyone preparing for the CCA-F exam, including complete beginners.
> **How to use it:**
> 1. **New to Claude, agents or APIs?** Read **`CCAF_Prerequisites.md`** first (beginner explanations of LLMs, tokens, APIs, tools, agents, hooks, MCP, RAG and Claude Code, with self-checks). Then read **§0 Start here** below as a quick refresher of the terms.
> 2. **Day 1:** read the guide top to bottom once. Don't try to memorize everything; aim to understand the *why*.
> 3. **Day 2:** re-read only the **Must-know** boxes, the **Memory stories**, the **drills**, the **trap list (§9)** and the **flash review (§12)**.
>
> **Symbols used:** ✅ right answer / do this · ❌ wrong answer / don't do this · ⚠️ easy to get wrong · 🧪 practice drill · 🟢 plain-English summary

---

## 0. Start here: the basics in plain English

### 0.1 How a Claude-powered app works (the 1-minute story)

1. **Your app sends a request** to Claude through the **Claude API** (the "Messages API"). The request contains:
   - a **system prompt**: standing instructions ("You are a support agent for ACME…"),
   - the **messages** so far: what the user said and what Claude answered,
   - a list of **tools** Claude may use (e.g. `lookup_order`).
2. **Claude replies.** Either it answers in text, or it says *"please run this tool with these inputs"* (a **tool call**).
3. **Your code runs the tool** (Claude never runs anything itself), then sends the **tool result** back to Claude.
4. Steps 2–3 repeat until Claude says it is finished. This repeat cycle is the **agent loop**.

That's an **agent**: Claude + tools + a loop. Almost every exam question is about making this loop **reliable**, **safe**, **cheap** or **accurate**.

### 0.2 Glossary (look words up here whenever you get stuck)

**Core ideas**

| Term | Plain meaning |
|---|---|
| **LLM / model** | The AI (Claude) that reads text and writes text. |
| **Prompt** | The text you give the model. The **system prompt** is the standing instruction set; **user messages** are what the person types. |
| **Token** | A small chunk of text (roughly ¾ of a word). Cost, limits and context size are measured in tokens. |
| **Context window** | Everything the model can "see" in one request (instructions + history + documents + tool definitions). It has a size limit. |
| **Context** (in exam questions) | The information currently in that window. "Context fills up" = too much text in the window. |
| **Deterministic** | Always behaves the same way (normal code, rules, checks). |
| **Probabilistic** | Usually behaves the same way, but not always (anything the model decides). |
| **Hallucinate / invent** | The model makes up a fact, number or ID that isn't real. |
| **Stateless** | Remembers nothing between calls; you must resend the history every time. The Claude API is stateless. |

**Agents and tools**

| Term | Plain meaning |
|---|---|
| **Tool** | A function your code offers to Claude (e.g. `get_customer`). Claude decides when to ask for it; your code runs it. |
| **Tool description** | The text that tells Claude what a tool does and when to use it. Claude chooses tools mostly by reading these. |
| **Tool call / `tool_use`** | Claude asking your code to run a tool. |
| **Tool result / `tool_result`** | What your code sends back after running the tool. |
| **`stop_reason`** | A field in Claude's reply saying *why* it stopped: `tool_use` (wants a tool run), `end_turn` (finished), `max_tokens` (ran out of output space). |
| **Agent loop** | The code that keeps calling Claude and running tools until `stop_reason` is `end_turn`. |
| **Workflow** | Fixed steps decided by your code (step 1 → step 2 → step 3). The opposite of an agent deciding its own next step. |
| **Coordinator / orchestrator** | The "manager" agent that splits a big job and hands pieces to other agents. |
| **Subagent** | A "worker" agent the coordinator starts for one piece of the job. It has its own separate context. |
| **Agent SDK** (Claude Agent SDK) | Anthropic's toolkit for building agents. It provides the loop, subagents (`AgentDefinition`, the Task/Agent tool), hooks and sessions. |
| **Hook** | Your own code that runs automatically at a fixed moment, e.g. **before** a tool runs (PreToolUse) or **after** (PostToolUse). Hooks always run, so they enforce rules. |
| **Escalation** | Handing the case to a human. |
| **Session** | One conversation with an agent. It can be **resumed** (continued later) or **forked** (copied to try another path). |

**MCP (Model Context Protocol)**

| Term | Plain meaning |
|---|---|
| **MCP** | A standard "plug" that connects AI apps to outside systems (Jira, GitHub, databases). Build the connector once, use it in any MCP-compatible app. |
| **MCP server** | The program that offers tools/data for one system (e.g. a Jira MCP server). |
| **MCP client** | The app that connects to servers (e.g. Claude Code, your own agent). |
| **Tools / Resources / Prompts** | The three things an MCP server can offer: actions, read-only data, and reusable prompt templates. |
| **`isError`** | A flag in an MCP tool result meaning "the tool failed", so the model can see the failure and react. |
| **JSON-RPC** | The message format MCP uses underneath. You rarely deal with it directly. |

**Claude Code**

| Term | Plain meaning |
|---|---|
| **Claude Code** | Anthropic's coding assistant that runs in your terminal/IDE. It reads, edits and runs code in your project. |
| **CLAUDE.md** | A markdown file of instructions Claude Code reads automatically (team conventions, how to run tests…). |
| **Slash command** | A saved prompt you run by typing `/name` (e.g. `/review`). |
| **Skill** | A packaged procedure (instructions + optional scripts) Claude loads only when it's relevant. |
| **Plan mode** | Claude investigates and proposes a plan; nothing changes until you approve. |
| **Headless / non-interactive** | Running Claude Code from a script with no human to answer questions (`claude -p`). |
| **`~` (tilde)** | Your home folder. `~/.claude/` = your personal settings; `.claude/` inside a repo = the team's shared settings. |
| **Glob pattern** | A file-name pattern, e.g. `**/*.test.ts` = "every file ending in .test.ts in any folder". |

**Software-delivery words**

| Term | Plain meaning |
|---|---|
| **Repo (repository)** | A project's code folder, tracked with **git** (version control). "Committed to the repo" = shared with the whole team. |
| **PR (pull request)** | A proposed code change that teammates review before it's merged. |
| **CI/CD** | Automated pipelines that test/review/deploy code on every change (e.g. GitHub Actions). No human is watching while they run. |
| **Pre-merge check** | An automated check that must finish before a PR can be merged, so someone is waiting for it. |
| **SLA** | A promised deadline, e.g. "results within 30 hours". |
| **Idempotent** | Safe to run twice: running it again doesn't repeat the effect (no double charge). |
| **Backoff (exponential)** | Waiting longer between each retry (1s, 2s, 4s…) so a struggling service can recover. |
| **Environment variable (`${VAR}`)** | A value (like a password/token) stored outside the code, so secrets aren't committed. |

**Structured output**

| Term | Plain meaning |
|---|---|
| **JSON** | A standard text format for data: `{"name": "Ana", "age": 30}`. |
| **JSON Schema** | A description of what valid JSON must look like (which fields, which types, which are required). |
| **Required / optional / nullable** | Field must be present / may be left out / may be `null` ("no value"). |
| **Enum** | A field that may only take one of a fixed list of values (e.g. `"software"`, `"hardware"`, `"other"`). |
| **Few-shot examples** | A few worked examples placed in the prompt to show Claude exactly what you want. |
| **Pydantic** | A Python library that checks data against a schema and rules. |
| **Message Batches API** | Send many requests at once, get results later (up to 24h), at ~half price. |
| **Prompt caching** | Re-using a large, unchanged start of a prompt across calls to save cost and time. |

---

## 1. The exam in 30 seconds

| Item | Detail |
|---|---|
| Questions | 60, **all single-answer**: 1 correct + 3 incorrect options (no "choose two") |
| Time | 120 minutes (~2 min per question) |
| Pass mark | 720 on a 100–1,000 scale |
| Structure | 4 of 6 scenarios picked at random, ~15 questions each |
| Delivery | Online proctored or Pearson test center (English / Japanese) |
| Eligibility | Claude Partner Network organization email, age 18+, government ID |

**Domains and weights** (a "domain" is a topic area; the % is its share of the questions)

| # | Domain | Weight | In plain words |
|---|---|---|---|
| D1 | Agentic Architecture & Orchestration | **27%** | How agents loop, delegate to subagents, and follow rules |
| D2 | Tool Design & MCP Integration | 18% | How to design the tools agents use, and connect systems via MCP |
| D3 | Claude Code Configuration & Workflows | 20% | How to set up Claude Code for a team and for CI |
| D4 | Prompt Engineering & Structured Output | 20% | How to write clear prompts and get reliable JSON out |
| D5 | Context Management & Reliability | 15% | How to keep agents accurate in long conversations and when things fail |

**The six scenarios** (you get four of them; each is a "story" that ~15 questions are set in)

1. Customer Support Resolution Agent
2. Code Generation with Claude Code
3. Multi-Agent Research System
4. Developer Productivity with Claude
5. Claude Code for Continuous Integration (CI/CD)
6. Structured Data Extraction

> 📝 **Note:** new scenarios can be introduced in the exam, but these 6 are the ones mostly asked. If you meet an unfamiliar scenario, don't panic — the same principles from this guide (code over prompt, clear tool descriptions, structured errors, explicit context) still answer it.

---

## 2. The one rule that answers most questions

> ### 🔑 "If it MUST happen, put it in CODE. If it SHOULD happen, put it in the PROMPT."

- **Code** = hooks, JSON schemas, permission gates, separate tools, validation functions. These are **deterministic**: they always run.
- **Prompt** = system-prompt instructions, examples, guidance. These are **probabilistic**: Claude usually follows them, but not always.

**Memory story — The Bank Vault:** A bank doesn't put a sign on the vault saying *"Please don't take money unless authorized."* It puts a **lock** on it. Refund limits, identity checks and deletions are vaults, so they need locks (code), not signs (prompts).

When you see an answer option like *"Add a stronger instruction to the system prompt"* for a safety or compliance rule, it's almost always **wrong**.

### 2.1 The enforcement ladder (strongest → weakest)

"Where should this rule live?" Go down the ladder and stop at the first one that fits.

| Rank | Where the rule lives | Pick it when |
|---|---|---|
| 1 | **Inside the tool / backend** that does the action (e.g. `process_refund` itself checks the limit and returns `pending_approval`) | You own the tool and the rule is about *that* action. No caller can get around it. |
| 2 | **Hook** (PreToolUse / PostToolUse) | You can't change the tool, or one policy covers several tools |
| 3 | **Orchestrator code after the loop** | You need an outcome guaranteed **however** the loop ends (max turns, error, stopped early) — e.g. "if no resolution was recorded, escalate with the information gathered" |
| 4 | Prompt instruction | Preferences and style only ("should") |

> If two options are both "code", prefer the one **closest to the action** (inside the tool > a hook that sets a flag). A hook only guards individual tool calls; it can't guarantee what happens when the loop ends without calling any tool.

---

## 3. Domain 1 — Agentic Architecture & Orchestration (27%)

> 🟢 **In plain words:** how an agent decides when to keep going and when to stop, how a "manager" agent splits work among "worker" subagents, how rules are enforced with hooks, and when to hand a case to a human. This is the biggest domain.

### 3.1 The agent loop

```
send request (messages + tools)
   │
   ▼
check response.stop_reason
   ├── "tool_use"   → run the tool(s) → append tool_result → loop again
   ├── "end_turn"   → Claude is finished → stop
   ├── "max_tokens" → output was cut off → raise limit / continue / handle
   └── (others, e.g. "pause_turn", "refusal") → handle explicitly
```

> **Must-know**
> - The loop is controlled by **`stop_reason`**, never by searching Claude's text for words like "done" or "finished".
> - Every `tool_use` block needs a matching `tool_result` (same `tool_use_id`) in the next user message.
> - Set a **maximum iteration count** as a safety net, but it's a backstop, not the main stop signal.
> - Tool results are **appended to the conversation history** each time round, so the model can reason about its next action.
> - Official anti-patterns (wrong ways to stop): parsing natural-language signals ("I'm done"), **an arbitrary iteration cap as the main stop**, treating "the assistant returned text" as "finished" (a reply can contain text *and* a tool call).
> - **Model-driven** decisions (Claude picks the next tool from context) vs **pre-configured decision trees / fixed tool sequences** (your code decides) — know which the scenario needs.

**Memory story — The Waiter:** A waiter (your loop) keeps going back to the kitchen while the chef (Claude) says *"I need an ingredient"* (`tool_use`). The waiter stops only when the chef rings the bell (`end_turn`), not when the chef happens to mutter "almost done".

### 3.2 Workflow or agent?

| Use a **workflow** (fixed steps, code decides order) | Use an **agent** (Claude decides next step) |
|---|---|
| Steps are known in advance | Path is open-ended / depends on what's found |
| e.g. extract → validate → save | e.g. investigate a bug, research a topic |
| Cheaper, faster, predictable | Flexible, but costs more and is harder to test |

Common workflow patterns:
- **Prompt chaining** — the output of step 1 becomes the input of step 2.
- **Routing** — first classify the request, then send it to the right specialist.
- **Parallelization** — split the work, run the pieces at the same time, merge the results.

> Rule of thumb: **use the simplest thing that works.** Don't build multi-agent systems for a fixed 3-step process.

### 3.3 Coordinator and subagents (hub-and-spoke)

```
                 ┌──────────────┐
                 │ Coordinator  │  ← splits the task, delegates, merges results
                 └──────┬───────┘
          ┌─────────────┼─────────────┐
     ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
     │Subagent │   │Subagent │   │Subagent │   ← each has its OWN SEPARATE context
     │ search  │   │ search  │   │ analyze │     and only the tools it needs
     └─────────┘   └─────────┘   └─────────┘
```

> **Must-know**
> - **Subagents do NOT share memory** with the coordinator or with each other. They know only what you put in their prompt.
> - The coordinator must write a **complete brief**: goal, relevant facts already found, constraints, and the exact output format wanted.
> - Subagents report back to the coordinator; they don't talk to each other directly.
> - Run independent subagents **in parallel** (several subagent calls in one turn) to save time.
> - In the Agent SDK, the coordinator needs the subagent-spawning tool (the **Task** tool, renamed **Agent** in newer versions) in its allowed tools.
> - Exam wording: **`allowedTools` must include `"Task"`** for a coordinator to spawn subagents. Parallel subagents = **multiple Task tool calls in ONE coordinator response** (not spread across separate turns).
> - **`AgentDefinition`** configures each subagent type: **description** (when to use it), **system prompt**, and **tool restrictions**.
> - The coordinator routes **all** communication between subagents (so it can observe everything, handle errors the same way, and control what information flows where). It also **splits the scope** so subagents don't duplicate work (a different subtopic or source type per agent).
> - **A customer asks several things at once** (refund + address change + billing question) → split into separate items, investigate each **in parallel using shared context**, then combine into **one unified answer**.
> - Give each subagent **only the tools it needs** ("least privilege"; it also chooses tools better).

**Memory story — The New Contractor:** You hire a contractor to fix your kitchen. They didn't hear your 2-hour conversation with your spouse. If you just say *"fix it like we discussed"*, they'll guess. You must hand them a written job sheet. **Subagents are contractors: hand them the job sheet.**

### 3.4 Task decomposition (splitting a big job)

- Split by **meaning / sub-question**, not by mechanical chunks. ("Market size", "competitors", "regulation", not "pages 1–10, 11–20".)
- A bad split leaves **gaps** or **overlaps**. If the final report **misses a whole area**, the fault is usually the **coordinator's split**, not the subagents (they did what they were asked).
- Let the coordinator **iterate**: review the results, find gaps, send follow-up subagents.

### 3.5 Hooks for workflow rules

A hook is your code that runs automatically at a set moment. Because it always runs, it enforces rules.

| Hook | Fires | Typical use |
|---|---|---|
| **PreToolUse** | Before a tool runs | Block or allow; e.g. block a refund > $500, require a verified customer before account changes |
| **PostToolUse** | After a tool runs | Clean/normalize results, trim long output, log, convert formats (e.g. dates) |
| **Tool-call interception** (a PreToolUse use) | Before an outgoing call | Block calls that break policy (e.g. refund > $500) and **redirect** to another path such as human escalation |
| Others (e.g. Stop, UserPromptSubmit, SessionStart) | Session events | Checks before finishing, add context at the start |

> PostToolUse example the exam likes: different tools return dates as **Unix timestamps, ISO 8601 strings and numeric status codes** — a PostToolUse hook **converts them all to one format** before the model reasons over them.

**Memory story — The Airport:** PreToolUse is the **security check before boarding** (you can be stopped). PostToolUse is **baggage claim** (your stuff gets processed and handed over cleanly).

### 3.6 Human escalation

Escalate (hand to a human) when:
- ✅ The customer **explicitly asks for a human** → do it **immediately**, without first investigating or trying to solve it.
- ⚖️ The customer is **frustrated but hasn't asked for a human**, and the issue is something the agent can handle → **acknowledge the frustration and offer to resolve it**; escalate if they **ask again**.
- ✅ **Policy is unclear or says nothing** about the request (e.g. a competitor price-match when the policy only covers price adjustments on your own site) → escalate. Gaps and exceptions in policy trigger escalation; mere complexity does not.
- ✅ A lookup returns **several matching customers** → **ask for more identifying details**; never pick one by a guess (e.g. "the most recent").
- ✅ **Policy** says this case needs a human (e.g. above a limit, legal threat, exception).
- ✅ The agent **can't make progress** (repeated failures, missing information it can't get).

Don't escalate based on:
- ❌ How the customer sounds alone ("they sound angry").
- ❌ Claude's own confidence score (models aren't good at judging their own confidence).

**Agent escalates the wrong cases** (sends easy cases to humans, but handles hard policy-exception cases itself): add **explicit escalation criteria + a few examples** of "escalate" vs "resolve" to the system prompt. That's the right first fix — not a confidence threshold, a trained classifier, or sentiment analysis. (Escalation *judgement* is taught with criteria and examples; hard *limits* like refund caps are enforced in code.)

When escalating, send a **structured handoff**: customer ID, the issue, what was tried, what's still pending, recommended action. **Not** the raw transcript (the human may not have access to it, and it's too long).

### 3.7 Sessions: resume, fork, restart

| Situation | Choice |
|---|---|
| Continue the same work, the earlier context is still correct | **Resume** the session |
| Earlier context still correct, but **a few known files changed** since last time | **Resume and tell the agent exactly which files changed** (so it re-reads only those) |
| Try two different approaches from the same starting point | **Fork** the session (`fork_session` in the SDK) |
| Context **mostly** out of date (big refactor everywhere) or overloaded | **Start fresh** with a short summary of what matters |

> ⚠️ Don't over-apply "refactor → fresh session". Ask **"is most of the old context still valid?"** Yes → resume + tell it what changed. No → fresh + summary. Never resume *silently* after changes, and never paste a whole old transcript into a new session.

### 3.8 Briefing subagents (and when not to start one)

- A good brief = **goal + relevant context + constraints + quality criteria + output format**. Not a step-by-step script (brittle, and it stops the subagent using judgement) and not a one-line "research X thoroughly" (too vague).
- **Don't start a subagent** when the coordinator already has the context and the task is small — the overhead and lost context outweigh any benefit.
- Pass previous agents' findings **directly in the next agent's prompt**. There is no automatic inheritance, and don't make it "fetch the other agent's history". (Shared stores / vector databases are only for very large scale.)
- Keep **source details as separate structured fields** (url, title, date, quote), apart from the content. Citations written inside prose get lost when agents summarize.

### 3.9 Iterative research loop (fixing "the report lacks depth")

```
search → analyze ──(structured gap list: "no data on token refresh")──► coordinator
   ▲                                                                       │
   └──────────── targeted search for each gap ◄────────────────────────────┘
                 then re-run analysis … until coverage criteria are met
```

- The agent that **sees** the gap (the analyst reading the documents) reports it in a **structured field**. That beats: the coordinator guessing gaps from prose, a planner up front (it can't predict what the sources will lack), or confidence scores for manual review.
- For varied / changing kinds of question, let the **coordinator decide at runtime** which subagents to call. Fixed routing or a regex classifier only suits stable, known categories.

### 3.10 Open-ended tasks and handling partial failure

- **Open-ended exploration** (e.g. "improve test coverage in a legacy repo"): first map the code cheaply (Glob/Grep for structure), prioritize by impact, then **adapt the plan** as you learn. Not a rigid full plan up front, not reading every file, not a random order.
- **Part of a multi-step action failed:** deliver what succeeded, say clearly what didn't, offer to retry or escalate. **Never report a failed step as done.**
- **Crash recovery for a pipeline:** each agent writes a **structured state export** (a checkpoint) to a known place; on restart the coordinator loads a **manifest** (an index of those checkpoints) and gives each agent only the state it needs. Not raw conversation logs (too big), not vector search (loses detail), not each agent reloading on its own (no coordination).

### 🧪 D1 scenario drill

| Problem | Best answer | Tempting wrong answer |
|---|---|---|
| Support agent invents order numbers | Give it a real `lookup_order` tool / check IDs against the system | "Tell it in the prompt not to make up numbers" |
| Final research report includes claims no subagent found | Fix the orchestration: the synthesizer may only use subagent outputs that have sources | "Use a bigger model" |
| Agent processes a refund before verifying identity, ~5% of the time | PreToolUse hook / gate requiring `verified=true` before the refund tool runs | "Put VERIFY FIRST in capital letters" |
| Report covers only 2 of 4 required subtopics | The coordinator's split was incomplete — fix the decomposition | "Subagents need better search tools" |
| Customer says "Let me talk to a person" | Escalate immediately with a structured summary | "Try one more time to solve it first" |
| Agent loop ends early because the reply said "almost resolved" | Loop on `stop_reason` (`tool_use` → continue, `end_turn` → stop) | "Raise the iteration cap" |

---

## 4. Domain 2 — Tool Design & MCP Integration (18%)

> 🟢 **In plain words:** Claude picks tools by reading their descriptions, so tools must be clearly named, clearly described, and not overlap. When a tool fails it must say *why* in a structured way. MCP is the standard way to plug outside systems in.

### 4.1 Tool descriptions = how Claude chooses

A good description says **what it does, when to use it, when NOT to use it, what inputs it needs, and what it returns**.

| Bad | Good |
|---|---|
| `get_orders`: "Calls OrdersService v2 via REST" | `get_customer_orders`: "Returns a verified customer's recent orders (ID, date, status, total). Use when the customer asks about an existing order. Requires customer_id from verify_customer. Do not use for product search." |

> Two tools with overlapping descriptions (`search_docs` vs `find_documents`) → Claude picks the wrong one. **Fix the descriptions, or rename/merge the tools.**

### 4.2 Structured errors

When a tool fails, return an error the agent can act on, not just "failed":

```json
{
  "isError": true,
  "errorCategory": "transient",
  "isRetryable": true,
  "message": "Inventory service timed out after 5s. Safe to retry."
}
```

| Category | Example | Retry? |
|---|---|---|
| Transient (temporary) | timeout, 503 | ✅ Yes (with backoff) |
| Validation (bad input) | bad date format | Fix the input, then retry |
| Permission | not authorized | ❌ No, escalate |
| Business rule | refund exceeds policy | ❌ No, explain / escalate |

> Also keep **"no results found"** (a valid, empty answer) separate from **"lookup failed"** (an error). Mixing them makes the agent tell customers "you have no orders" when the database was actually down.

**Who retries? (common exam twist)**

| Error | Who handles it |
|---|---|
| Transient (timeout, 503, rate limit) | The **tool itself retries** with limited exponential backoff; it returns a structured error only after its retries run out |
| Validation (bad input) | Returned **immediately** with useful detail → the **agent** fixes its input |
| Permission / business rule | Returned immediately → agent explains or escalates (no retry) |

> When local retries run out, pass on **structured context** — failure type, the query that was attempted, any partial results, alternative approaches — **never a generic "search unavailable" / "Operation failed"** message. Business-rule errors carry `isRetryable: false` + a **customer-friendly explanation** the agent can repeat to the customer.

**MCP error layers (two different kinds of error):**
- An **unknown tool** or a **malformed JSON-RPC request** → a **JSON-RPC protocol error** (the model usually never sees it).
- A failure **while the tool runs** (404, 503, business rule) → a normal tool result with **`isError: true`**, so the model can see it and react.
- **Invalid or missing arguments:** the current MCP spec (2025-11-25) says return these as an **`isError` tool result** with a clear message, so the model can fix its call and retry.
- **Exam tip:** if one option says "protocol error for unknown tool / malformed request, `isError` for execution failures", that's the safe pick.

**Memory story — The Doctor's Report:** "You're sick" is useless. "You have a viral cold, it'll pass in 3 days, rest" tells you what to do. Error messages must tell the agent **what happened and what to do next**.

### 4.3 How many tools, and which ones

- Too many tools on one agent (e.g. 18+) → it chooses badly. Give each agent **4–5 relevant tools**.
- Agents given tools **outside their job misuse them** (e.g. a synthesis agent starts doing web searches).
- **A narrow cross-role tool** for a frequent need: e.g. give the synthesis agent a small `verify_fact` tool for simple fact-checks (the 85% case), while complex checks still go **through the coordinator** to the search agent. Not "give it all the search tools", not "save every check for the end".
- Replace general tools with **constrained** ones (e.g. `fetch_url` → `load_document`, which only accepts document URLs).
- Split a general tool into purpose-specific tools with defined inputs/outputs (e.g. `analyze_document` → `extract_data_points`, `summarize_content`, `verify_claim_against_source`).
- **System prompt wording affects tool choice:** keyword-heavy instructions ("always *search* first…") can tie Claude to the wrong tool even when descriptions are good — check the system prompt when tool choice goes wrong.
- Good descriptions include **input formats, example queries, edge cases and boundaries** (when to use this one vs the similar one).
- Split **read** actions and **write/destructive** actions into separate tools. Destructive tools can require a **confirmation token** or human approval.
- Make write tools **idempotent** where possible (e.g. an idempotency key), so a retry doesn't charge twice.
- Prefer **specific** tools (`get_order_status`) over a general super-tool (`run_sql`) for safety and clarity.

**Memory story — The Toolbox:** A surgeon gets the 5 instruments laid out for this operation, not the whole hospital supply room. And the scalpel isn't kept in the same drawer as the cotton swabs.

**Overlap vs overload — different problems, different fixes**

| Problem | Fix |
|---|---|
| Two tools **overlap** (`analyze_content` / `analyze_document`, near-identical descriptions) | **First step: expand/sharpen the descriptions** (inputs, example queries, edge cases, when to use vs the other). Then **rename** to remove the overlap (e.g. `analyze_content` → `extract_web_results`). **Merge** only if they truly do the same job — valid, but more effort than a first step |
| **Too many unrelated** tools on one agent | Split across specialist subagents, or use **tool search with `defer_loading`** (tools are loaded only when needed) |

### 4.4 Tool interface design patterns

| Situation | Pattern |
|---|---|
| Which parameters are required depends on an "operation"/"category" field | **Split into one tool per operation** (better than schema if/then conditions, optional parameters, or validate-and-retry) |
| Two users can both "check" then both "act" (double booking) | One **atomic** check-and-act tool (does both in one step) |
| Very large result sets | Return the first page + **total count + cursor** (a pointer to the next page) |
| Multi-step workflows | Tools return **stable IDs + metadata**, not prose/titles/URLs, so the next call can use them |
| Free-text names/dates cause the wrong target | **Resolve, then act**: a lookup tool returns an ID; the action tool takes that ID |
| Agent invents IDs | The tool description states where the ID comes from: *"order_id must come from `lookup_order`; never invent it"* (fixes the root cause) + server-side validation (safety net) |
| Results of write/action tools | Return rich structured details (what changed, cost, target), not a bare "OK" |
| Deciding if a human must review | Compute it in code: return `requires_review: true` + `review_reasons`. If a confidence score is used, it must be **per field and calibrated against a labeled validation set** — never the model's raw self-confidence |
| Destructive action on an unclear target | Show the candidates with distinguishing details → one-click confirmation |
| What structured tool results actually give you | Reliable extraction of values by the agent. They do **not** save tokens, make output deterministic, or validate data |

- **Parameter descriptions** are how Claude *understands* what to pass (format, source, meaning). A schema / `strict` mode / code validation is what *guarantees* the shape. If the question is "Claude passes the wrong kind of value", fix the **description**; if it's "malformed input must be impossible", use the **schema / strict**.

### 4.5 MCP essentials

MCP servers can offer three kinds of things:

| Primitive | Who decides to use it | Purpose | Example |
|---|---|---|---|
| **Tools** | The model | Actions Claude can call | `create_ticket` |
| **Resources** | The application | Read-only data offered to the client | `docs://policies/refunds` |
| **Prompts** | The user | Reusable prompt templates | `/summarize-incident` |

- **Transports** (how client and server talk): `stdio` (a local process) and HTTP-based (remote servers).
- MCP standardizes integrations: build the server **once**, use it from any MCP client (Claude Code, Claude apps, your own apps).
- With **several MCP servers configured**, all their tools are discovered when they connect and are available **at the same time**.
- Where servers are configured: **project `.mcp.json`** (shared team tools, `${ENV_VAR}` for secrets) vs **user `~/.claude.json`** (personal/experimental servers). Both are available together.
- If the agent keeps using the built-in **Grep** instead of a more capable MCP tool → **improve the MCP tool's description** (what it can do, what it returns) so the agent prefers it.
- **Resources as catalogs** (issue list, document tree, database schema): the agent sees what exists without many exploratory tool calls → less context used.
- For standard systems (Jira, GitHub, Slack…) **use an existing MCP server**; build a custom one only if none fits. Not curl commands in Bash, not exported copies of files.

### 4.6 Built-in Claude Code tools

| Need | Tool |
|---|---|
| Find files by name/pattern (`**/*.test.ts`) | **Glob** |
| Search **inside** files for text/regex ("who calls `processPayment`?") | **Grep** |
| Read a file | **Read** |
| Change part of a file | **Edit** |
| Create/overwrite a whole file | **Write** |
| Run commands/tests | **Bash** |

**Memory trick:** **G**lob = **G**et file names; **Grep** = **G**rab text inside.

### 🧪 D2 scenario drill

| Problem | Best answer |
|---|---|
| `delete_account` fires when the user only *asks* about deletion | Split into a read-only info tool + a destructive tool that requires a confirmation token |
| Agent tells customer "no orders" during a database outage | Return a structured error (`isError`, transient), different from an empty result |
| Agent with 20 tools keeps choosing the wrong one | Reduce each agent's tool set; split into specialist subagents |
| Claude confuses two similar search tools | Rewrite descriptions with "use when / don't use when", or merge |
| A retry caused a double payment | Idempotency key on the payment tool |
| Tool fails on timeouts and the agent wastes turns retrying | Retry transient errors **inside the tool** with backoff |
| Two customers booked the same slot | Atomic check-and-book tool |
| `manage_records(operation, …)` gets wrong parameter combinations | One tool per operation |
| Team needs Jira in Claude Code | Use the existing Jira MCP server via `.mcp.json` |

---

## 5. Domain 3 — Claude Code Configuration & Workflows (20%)

> 🟢 **In plain words:** where to put instructions so the right people get them (personal vs team files), how to make reusable commands and skills, when to plan before changing code, how to enforce rules in Claude Code, and how to run Claude Code automatically in CI pipelines.
>
> **Golden rule for this domain:** anything in **`~/.claude/`** (your home folder) is **personal**. Anything in **`.claude/`** or **`CLAUDE.md` inside the repo** is **shared with the team** through git.

### 5.1 CLAUDE.md hierarchy (which instruction file applies)

| Level | Location | Who gets it | Shared via git? |
|---|---|---|---|
| Enterprise / managed policy | Org-managed system location | Everyone in the organization | Managed by IT |
| **User** | `~/.claude/CLAUDE.md` | Only you, in all your projects | ❌ No |
| **Project** | `./CLAUDE.md` (or `./.claude/CLAUDE.md`) | Everyone on the repo | ✅ Yes |
| Subdirectory | `./some/dir/CLAUDE.md` | Loaded when working in that folder | ✅ Yes |

> **Must-know**
> - "My teammate doesn't get the instruction" → it's probably in **your user-level file**, not the project file.
> - Keep CLAUDE.md **lean**: short, specific, testable rules. Long CLAUDE.md files get ignored.
> - You can split content and import other files (e.g. `@path/to/file.md`) to keep it modular.
> - Organization/security rules at the managed level take priority over personal preferences.

**Memory story — School Rules:** The **school rulebook** (enterprise) beats the **classroom rules** (project), which apply to everyone in class, while your **personal notebook** (user) helps only you. A new student can't see your notebook.

### 5.2 Path-specific rules: `.claude/rules/`

- Markdown files with **glob patterns in their frontmatter** (the settings block at the top), e.g. `paths: ["**/*.test.ts"]`, so they load only when Claude works on matching files.
- Use them when a convention applies to **one kind of file spread across many folders** (tests, migrations, API handlers). Better than copying the rule into many subdirectory CLAUDE.md files.

### 5.3 Commands and skills

| Feature | Where | Use for |
|---|---|---|
| Custom slash command (project) | `.claude/commands/<name>.md` | A team-shared repeatable prompt, e.g. `/review` |
| Custom slash command (personal) | `~/.claude/commands/<name>.md` | Only you |
| **Skill** | `.claude/skills/<name>/SKILL.md` (+ scripts/files) | A packaged procedure Claude loads when relevant; can restrict tools and run in a separate (forked) context |
| **Subagent** | `.claude/agents/<name>.md` | A specialist with its own context, prompt and tool list |

> Skill vs CLAUDE.md: **CLAUDE.md = always-on facts/rules**; **skill = on-demand procedure**. A skill that produces lots of exploratory output should run in a **forked (isolated) context** so it doesn't clutter the main session.

**Skill frontmatter (settings at the top of SKILL.md) — know all three:**

| Field | Purpose |
|---|---|
| `context: fork` | Runs the skill in a **separate sub-agent context**; long/exploratory output (codebase analysis, brainstorming) stays out of the main conversation, only the result comes back |
| `allowed-tools` | Limits which tools the skill may use (e.g. only file writes, nothing destructive) |
| `argument-hint` | Prompts the developer for required inputs when they run the skill without arguments |

- Want a personal version of a team skill → create it in **`~/.claude/skills/` under a different name** so teammates aren't affected.
- `.claude/rules/` can also simply **split a big CLAUDE.md** into topic files (`testing.md`, `api-conventions.md`, `deployment.md`); add `paths:` globs (e.g. `paths: ["terraform/**/*"]`) to load them only for matching files.
- **Combine modes:** plan mode to investigate/design (e.g. a library migration touching 45+ files), then direct execution to carry out the plan.

### 5.4 Plan mode vs direct execution

| Plan mode | Direct execution |
|---|---|
| Big, multi-file, risky or unclear changes | Small, clear, single-file fix |
| Architecture decisions, migrations | Typo, rename, add one test |
| Claude explores and proposes; nothing changes until you approve | Claude edits right away |

**Memory story — The Builder:** You don't need blueprints to hang a picture (direct). You do need them to add a second floor (plan mode).

The **Explore** subagent is useful for reading a big codebase without filling your main context with file contents.

### 5.5 Permissions and hooks in Claude Code

> **Official v1.2 rule — pick the tool by the kind of requirement:**
>
> | Requirement is a… | Use | Example |
> |---|---|---|
> | **Preference** ("should") | **CLAUDE.md** instruction | "Prefer functional components", naming conventions |
> | **Prohibition** ("must never") | **Settings permission rule** (deny) in `.claude/settings.json` | Never read/edit `.env`, never run `git push --force` |
> | **Action that must run every time** | **Hook** | Run the formatter after every edit, run tests before finishing, log every Bash command |
>
> CLAUDE.md is guidance (probabilistic). Permission rules and hooks are **enforced configuration** — Claude can't skip them.

- Settings files: project `.claude/settings.json` (shared), local `.claude/settings.local.json` (personal, this repo only), user `~/.claude/settings.json` (personal, all projects).
- Allow/deny rules for tools and commands. Hooks enforce things the model can't skip (e.g. run tests before stopping, block edits to `prod.env`).
- **Guarantee formatting/linting on every changed file** → a **PostToolUse hook with matcher `Edit|Write`** that runs the formatter (e.g. Prettier) as a command. A Stop hook with a *prompt-based* check is still the model's judgement; skills / rules / CLAUDE.md are prompt-level only.
- Two hook types: **command hooks** run a script (deterministic); **prompt-based hooks** ask a model (judgement, not guaranteed). For "must always", use a command hook.

### 5.6 Claude Code in CI/CD (automated pipelines)

> **Must-know**
> - **`claude -p "prompt"`** (`--print`) = non-interactive / headless. Without it, a CI job **hangs** waiting for someone to type.
> - **`--output-format json`** gives machine-readable results; add **`--json-schema`** to force a fixed shape so the pipeline can parse findings (e.g. post them as **inline PR comments**).
> - Restrict the allowed tools in CI.
> - **Independent review:** the session that wrote the code is a poor reviewer of it, because it **keeps its own reasoning** and rarely questions its own decisions. Use a **fresh session** to review.
> - Large PRs: review **each file** separately (focused), then do one **cross-file pass** for problems between files.
> - Give the reviewer explicit criteria and the earlier findings, so re-runs report only new/unaddressed issues (no **duplicate comments**).
> - **Test generation:** write testing standards, what makes a valuable test, and the available **fixtures** (ready-made test data) in **CLAUDE.md**, and **provide the existing test files**, so Claude doesn't propose tests that already exist.

**Memory story — The Robot Cashier:** A self-checkout machine can't stop and ask "paper or plastic?" every time. CI is the robot cashier: no questions allowed (`-p`), and the receipt must be printed in a fixed format (`--output-format json`).

### 5.7 MCP configuration in Claude Code

| Scope | File | Shared? |
|---|---|---|
| Project | `.mcp.json` in the repo root | ✅ Team |
| User | user config (`~/.claude.json`) | ❌ Only you |

- Never commit secrets: use **environment variable expansion**, e.g. `"Authorization": "Bearer ${GITHUB_TOKEN}"`.

### 5.8 CLI flags and commands you must recognize

| Flag / command | What it does | Exam trap |
|---|---|---|
| `-p` / `--print` | Non-interactive run (CI) | Without it CI hangs |
| `--output-format json` (+ `--json-schema`) | Machine-readable output | |
| `--continue` / `-c` | Reopens the **most recent** session in this folder | Not for "a specific named session" |
| `--resume <name or id>` / `-r` | Reopens a **specific** session (no argument = choose from a list) | |
| `--session-id <uuid>` | Sets the ID for a **new** session | Not the normal way to resume |
| `--append-system-prompt` / `--append-system-prompt-file` | **Adds** your text to Claude Code's default system prompt | ✅ Prefer this — keeps the built-in tool guidance |
| `--system-prompt` / `--system-prompt-file` | **Replaces** the whole default prompt | Loses the built-in tool/behaviour guidance |
| `--bare` | Skips auto-loading (hooks, MCP, plugins, skills, CLAUDE.md) for fast, repeatable scripted runs | Load what you need explicitly, e.g. `--append-system-prompt-file ./CLAUDE.md` |
| `--max-turns N`, `--max-budget-usd X` | Hard per-run limits, enforced by Claude Code itself | A CI job timeout is external; a smaller model isn't a limit |
| `--allowedTools` / `--disallowedTools` / `--tools` | `--allowedTools` = run these **without asking**; `--disallowedTools` = forbid; `--tools` = limit which built-in tools exist | Allowing a tool doesn't make Claude use it. To make a run read-only, restrict/deny the write tools |
| `--permission-mode` | How permission prompts behave (e.g. `plan`) | Not a cost/turn limit |
| `/memory` | Shows/edits which memory (CLAUDE.md) files are loaded | **First thing to check** when CLAUDE.md seems ignored |
| `/compact`, `/clear` | Summarize / wipe the conversation context | |

### 5.9 Where to put context (choose the narrowest correct place)

| Need | Put it in |
|---|---|
| Always-on team conventions | Project `CLAUDE.md` (lean) |
| A rule for files a **path pattern** can identify (`**/*.test.ts`, `migrations/**`) | `.claude/rules/*.md` with `paths:` globs — loads only when those files are touched |
| Standards that **only some packages** need and **no path pattern** identifies them | Each package's own `CLAUDE.md` with `@import` of the standards it needs (the package maintainers choose) |
| A one-off task with known example files | `@path/to/file` **in the prompt** — don't edit CLAUDE.md for one task |
| Managed Code Review (Claude GitHub App) skip rules / evidence rules | `REVIEW.md` at the repo root (CLAUDE.md = general conventions; the workflow prompt applies only to Action-based review) |

> Note: `@imports` inside the **root** CLAUDE.md load at startup — they organize content, they don't save tokens. Path-scoped rules are what save context.

### 5.10 Working patterns with Claude Code (iterating)

| Situation | Best pattern |
|---|---|
| Requirements unclear / you don't know what you want yet | Ask Claude to **interview you first** (it surfaces things like cache invalidation and failure modes), then implement |
| Complex logic with many edge cases | **Tests first**, then iterate by sharing the real failing test output |
| Edge-case bug Claude keeps "fixing" wrongly | Give **one concrete input + expected output** (or 2–3 such examples) |
| Several issues that **affect each other** (fixing one changes another) | Put them **all in one detailed message** so the fixes are designed together |
| Several **independent** issues | Fix them **one at a time**, one per iteration |
| Clear stack trace pointing at one function (even in unfamiliar code) | **Direct execution** — choosing plan mode depends on how clear and contained the change is, not on whether you know the module |
| Understand how a multi-file subsystem works | Build understanding **step by step**: **Grep to find entry points**, then **Read to follow imports and trace the flow** — never read every file up front |
| Find every use of a function exposed through wrapper modules | First list **all exported names** of the wrapper, then Grep for **each name** across the codebase |
| Long exploration session losing earlier findings | Agent keeps a **scratchpad / progress file** on disk and re-reads it |
| `Edit` fails because `old_string` isn't unique | **Read** the file, then **Write** the full updated file (or give Edit more surrounding text) |

### 🧪 D3 scenario drill

| Problem | Best answer |
|---|---|
| New teammate's Claude ignores the team's coding standard | Move the rule from `~/.claude/CLAUDE.md` to the project `CLAUDE.md` |
| Test conventions needed in 40 folders | A `.claude/rules/` file with a `**/*.test.*` glob |
| GitHub Action with Claude never finishes | Add `-p` (non-interactive) and `--output-format json` |
| Huge 30-file PR gets a shallow review | Per-file review passes + one cross-file integration pass |
| Team wants the same MCP server but each person has their own token | `.mcp.json` committed with `${ENV_VAR}` for the token |
| Migrating auth across 25 files | Plan mode first |
| A skill's long output clutters the main session | `context: fork` in the skill's frontmatter |
| Team-wide `/review` command | `.claude/commands/` in the repo, committed |

---

## 6. Domain 4 — Prompt Engineering & Structured Output (20%)

> 🟢 **In plain words:** vague prompts give inconsistent results, so say *exactly* what you want and show examples. When you need data out (JSON), make Claude fill a schema through a tool, then check the content with code. For huge non-urgent jobs, use the cheaper Batch API.

### 6.1 Clear, explicit criteria

| Vague (bad) | Explicit (good) |
|---|---|
| "Be conservative" | "Flag a security issue only if user input reaches a SQL query without parameterization" |
| "Only report high-confidence issues" | "Report only: (1) bugs causing wrong output, (2) security flaws. Skip style." |
| "Check the code" | "Check for: null handling, error paths, off-by-one in loops" |

> Too many false positives (wrong alarms) → **define the categories and what to skip**, don't just say "be more careful".

- **False positives destroy trust:** one noisy category makes developers ignore the accurate ones too. Fix: **temporarily switch off the noisy category** while you improve its prompt.
- **Consistent severity:** define each severity level with **concrete code examples**.
- Few-shot examples showing **acceptable patterns vs real issues** cut false positives and still generalize.
- Add a **`detected_pattern`** field to each finding so you can see which code patterns lead to findings developers **dismiss** (a feedback loop).

### 6.2 Few-shot examples

- Use **2–4 varied examples**, especially for **unclear/edge cases** and **output format**.
- Show the **reasoning** for why a case is flagged or not, so Claude learns the rule instead of copying.
- Use XML tags (`<example>`, `<document>`, `<instructions>`) to separate the parts of the prompt.

### 6.3 Guaranteed JSON: tool use + schema

The most reliable way to get valid JSON: define a "tool" whose input schema *is* the data you want, and make Claude call it.

```json
{
  "name": "record_invoice",
  "description": "Record fields extracted from an invoice document.",
  "input_schema": {
    "type": "object",
    "properties": {
      "invoice_number": {"type": "string"},
      "total":          {"type": "number"},
      "due_date":       {"type": ["string", "null"], "description": "ISO date or null if absent"},
      "category":       {"type": "string", "enum": ["software", "hardware", "services", "other"]},
      "category_detail":{"type": ["string", "null"]}
    },
    "required": ["invoice_number", "total", "due_date", "category"]
  }
}
```

`tool_choice` controls whether Claude must call a tool:

| `tool_choice` | Behaviour |
|---|---|
| `{"type": "auto"}` | Claude may answer in text or call a tool |
| `{"type": "any"}` | Claude **must** call some tool (it picks which) |
| `{"type": "tool", "name": "record_invoice"}` | Claude **must** call **this** tool |
| `{"type": "none"}` | No tool calls |

> **Must-know**
> - **Nullable/optional fields** for data that may be missing, so Claude returns `null` instead of **inventing** a value.
> - Add an **`"other"` enum value + a detail field** so unexpected categories aren't forced into a wrong bucket.
> - A schema guarantees the **shape** is valid, not that the **content** is correct (e.g. line items not adding up to the total, end date before start date).
> - `strict: true` on a tool guarantees the tool **inputs** match the schema exactly.

**Missing or odd data — pick the right representation**

| Data situation | Schema answer |
|---|---|
| A **single value** that may be absent (due date) | Nullable → `null` |
| A **list** where the document says "none" or lists nothing (allergies, attendees) | **Empty array `[]`** — keep the field required. ⚠️ Not `null` |
| Value present but **unclear** | An `"unclear"` / `"ambiguous"` enum value (+ note) |
| Value doesn't fit any category | `"other"` + detail field |
| Document legitimately has **several values** (original + amendment) | Capture **all** of them, each with source location + effective date — don't pick one |
| Totals must add up | Extract **`stated_total` and `calculated_total`**; mismatch → human review. Never auto-"fix" financial data |
| Messy input formats (dates, units) | Normalize during extraction with the schema + normalization rules in the prompt; code checks afterwards |

> Confidence fields don't stop invention — nullable / empty / "unclear" options do.

### 6.4 Validation-retry loop

```
extract → validate in code (sums, dates, formats)
            ├── OK → save
            └── fail → retry with: original document + previous output + SPECIFIC error message
                          (max N retries, then → human review queue)
```

- Retrying helps with **format or reasoning mistakes**.
- Retrying does **NOT** help when the information **isn't in the document**. Return null / flag for a human instead.
- Classic "retry won't fix it": the value is only in an **external document that wasn't provided**. Retry will fix: format mismatches, structural output errors.
- Syntax vs meaning: tool use + schema removes **syntax** errors (broken JSON); **semantic** errors (totals don't add up, value in the wrong field) need code validation (e.g. **Pydantic**) + a retry with the specific error.
- Self-check fields: `calculated_total` vs `stated_total`, and a **`conflict_detected`** true/false when the source itself contradicts itself.
- `tool_choice: "any"` when there are **several extraction schemas and you don't know the document type** — it guarantees a tool call (structured output) instead of text.

**Memory story — The Exam Paper:** A teacher who writes "wrong" on your answer doesn't help much. A teacher who writes "you added row 3 twice" lets you fix it. Retries need the **specific error**. But if the question asks about something not in the textbook, re-trying won't create the answer.

### 6.5 Message Batches API

| Fact | Detail |
|---|---|
| Cost | ~50% cheaper than standard calls |
| Speed | Results within **up to 24 hours** (often sooner), no guaranteed time |
| Matching | Use `custom_id` to match each result to its request |
| Failures | Resubmit **only the failed** items by `custom_id` |

> ✅ Good for: overnight reports, bulk extraction of 50k documents, weekly audits, **nightly test generation**.
> ❌ Bad for: **blocking** work (pre-merge checks, live chat), anything a person is waiting for.
> ⚠️ A batch request **can't do multi-turn tool calling** (it can't run a tool mid-request and continue). No guaranteed time (no latency SLA); you **poll** (check back) for completion. Results are matched by `custom_id`, so "results come back in a different order" is not a reason to avoid batches. Failed items: resubmit only those `custom_id`s **with a fix** (e.g. split documents that were too big for the context limit).

**Memory story — Laundry Service:** Drop-off laundry is half price but ready "by tomorrow". Great for your weekly washing, useless if you need a shirt for a meeting in 10 minutes.

**Batch deadline math:** worst case = **time waiting before you submit + 24h processing**. Choose the longest submission interval that still meets the deadline. Example (from the official guide): 30h SLA with 24h processing → submit every **4 hours** (max 4h wait + 24h = 28h ✅). One end-of-day batch = up to ~8h+ wait + 24h ❌.

**Batch strategy:** failures are **systematic** (same mistake everywhere) → improve the prompt on a **small sample first**, then batch. Failures are **varied / document-specific** → batch everything, then resubmit **only the failures** (by `custom_id`) with improved prompts.

### 6.6 Prompt caching (cost/latency)

- Cache **large, repeated beginnings** of prompts (long system prompt, big document, tool definitions). Content that changes goes **after** the cached part.
- Cuts cost and latency for repeated calls in real-time apps. It is not the same thing as batching.

### 6.7 Few-shot vs explicit instructions vs general principles

| Symptom | Fix |
|---|---|
| A check you can **list** gets skipped ("check every branch / every path") | **Explicit instruction** |
| **Inconsistent judgement** (level of detail, borderline cases, what counts, how to split items) | **Few-shot examples** of exactly those cases |
| The information is in the documents but in **varied formats** | Varied few-shot examples (not retries, regex or optional fields) |
| A long paragraph describing a behaviour isn't followed | Show it with few-shot examples instead |
| Human corrections reveal a recurring edge-case mistake | Add few-shot examples for that case (not fine-tuning, not regex patches) |
| Dozens of fragile if-then rules miss hidden cues | Replace them with **one general principle** (the "why"); keep only safety-critical rules explicit |
| "Report at most 5 issues" style limits | ❌ Trap — arbitrary limits hide real issues |

### 6.8 Prompt structure decisions

- **One prompt handling several concerns** (security + performance + style) where improving one hurts another → **split into focused prompts, one per concern**, each with its own examples, then merge.
- **Precision vs recall conflict** (catch everything vs only report real issues) → **two stages**: stage 1 finds everything with severity/confidence; stage 2 filters by explicit thresholds.
- **Match the output format to the content**: tables for numbers/comparisons, prose for narrative, lists for enumerations. Don't force one format for everything.
- **Output cut off at `max_tokens`** on a big job (e.g. a huge PR review in one tool call) → **split the input** into smaller calls and merge. Raising the limit or "be brief" isn't a guarantee; don't drop severity levels.
- **Prefill** (end the request with the start of Claude's reply) steers how the reply begins/its format. Not available with extended thinking or on some newer models.

### 6.9 Unclear requests (when to ask vs proceed)

| Situation | Behaviour |
|---|---|
| Context lets you work out what's meant | **State your assumptions, proceed, invite correction** |
| No context, and the possible meanings lead to **different actions** | Ask **one focused** clarifying question |
| About to do something **irreversible** (delete, send, pay) | Confirm first |
| ❌ Never | Ask a list of several questions at once, or assume silently |

### 🧪 D4 scenario drill

| Problem | Best answer |
|---|---|
| Extraction sometimes returns broken JSON | Tool use with `input_schema` + forced `tool_choice` |
| Model invents a due date when the invoice has none | Make `due_date` nullable and instruct "null if absent" |
| Totals don't match line items | Code validation + retry with the specific error |
| Reviewer flags too many style nits | Explicit criteria: what to report, what to skip, with examples |
| Need to process 50k docs by next week cheaply | Message Batches API with `custom_id` |
| Pre-merge PR check must finish in 3 minutes | Standard (real-time) API, **not** batch |
| Patient record says "no known allergies" | `allergies: []` (empty array), not `null` |
| Contract has an original and an amended date | Capture both with source + effective date |
| Review is good on security but style rules now dominate | Split into separate prompts per concern |
| User asks "update the report" and context makes it clear which one | State the assumption and proceed |

---

## 7. Domain 5 — Context Management & Reliability (15%)

> 🟢 **In plain words:** in long conversations the model loses details (numbers, IDs, promises), so keep key facts in a fixed block. When part of a system fails, report what failed plus what *did* work. Keep track of where each fact came from. Send uncertain or high-risk results to humans.

### 7.1 Long sessions lose detail

> **Must-know**
> - The usable context is **shorter** than the advertised window size. The model's grip on early details fades over long conversations.
> - Summarizing old turns loses **exact numbers, dates, IDs, amounts**.
> - Fix: keep a **persistent structured "case facts" block** (customer ID, order IDs, amounts, decisions) that's included in **every** request, outside the summarized history.
> - **Lost in the middle:** models pay most attention to the start and the end. Put key facts at the **top or bottom**, with clear headings.

**Memory story — The Hospital Chart:** Nurses change shifts, and the spoken "handover" gets fuzzy. But the **patient chart** at the bed (allergies, dosage, ID) is never summarized. That's your case-facts block.

### 7.2 Trim tool output

- Tools often return 40 fields when you need 5. Use **PostToolUse hooks** or wrapper code to keep only the needed fields **before** they pile up in context.
- Summaries also lose **what the customer was promised or expects** ("I was promised delivery by Friday") — keep that in the case-facts block too. Several issues in one session → a separate structured section per issue (order ID, amount, status).
- Combined inputs: put a **key-findings summary at the beginning** and organize details under **clear section headers** (reduces lost-in-the-middle).
- The next agent has a small context budget → change the **earlier (upstream)** agent to return **structured data** (key facts, citations, relevance scores) instead of long prose and reasoning.

### 7.3 Errors in multi-agent systems

A failing subagent should return:
- what it was asked to do,
- what failed and why (category),
- what it already tried,
- any **partial results** it did get.

❌ Don't: silently return empty results (the coordinator thinks "nothing exists").
❌ Don't: crash the whole pipeline because one subtask failed.

✅ The final report carries **coverage notes**: which findings are well-supported and which topic areas have **gaps because sources were unavailable**.

**Memory story — The Field Reporter:** A reporter who couldn't reach one source still files the story: "Got 3 of 4 interviews; the mayor's office didn't respond by deadline." They don't file nothing, and the newspaper doesn't stop printing.

### 7.4 Provenance (where each fact came from)

- Keep the **claim → source** link (URL/document, date, quote/location) through every summary step.
- When sources **disagree**, show both with their sources and dates. Don't silently pick one.
- Document-analysis step: finish the analysis **with both conflicting values included and labelled**; let the **coordinator** decide how to reconcile them before the final write-up.
- Reports: separate sections for **well-established vs disputed** findings, keeping each source's original wording and method.
- Prefer newer/authoritative sources, but say so openly.

### 7.5 Confidence and human review

- Send **low-confidence or high-stakes** items to human review.
- Measure accuracy **per document type / per field**, not just overall. 97% overall can hide 60% on handwritten forms.
- Keep **sampling** auto-approved items to check them.
- Use **stratified random sampling** (random samples from each group) of high-confidence extractions to measure the ongoing error rate and catch **new** kinds of error.
- Per-field **confidence scores** are useful only once **calibrated against a labeled validation set** (data where you know the right answers); then set review thresholds from that. (Contrast: raw self-reported confidence for *escalation* is unreliable.)
- Check accuracy **by document type and by field** before reducing human review; send low-confidence **or unclear/contradictory-source** extractions to humans so limited reviewer time is used well.
- Review setup: an **independent instance** (a separate session) catches more than "review your own work" instructions **or extended thinking** in the same session; a verification pass can attach a confidence to each finding for routing.

### 7.6 Reliability basics

- Retries with **exponential backoff** for temporary errors; **timeouts**; **circuit breakers** (stop calling a dependency that keeps failing).
- **Loop detection**: same tool + same input repeated → stop and escalate.

### 7.7 The Messages API is stateless

- Claude remembers **nothing** between API calls. Your code must resend the `system` prompt **and the full `messages` history** every call. "Claude forgets what the user said 3 turns ago" → the app isn't sending the history.
- There is **no `session_id`** in the Messages API. Roles are `user` and `assistant`; the system prompt is a **top-level `system` parameter** (there's no system message in the middle of the conversation).
- The system prompt is resent every turn, so instructions don't "expire" — **drift** in long chats happens because the growing conversation outweighs them. Fix: short **reminders in user turns** for critical rules (keep standing rules in the system prompt), or few-shot examples.
- **Version your system prompts** and keep each conversation on the version it started with (don't swap prompts mid-conversation).
- New **live outside information** (a webhook says "order shipped") → put it in the system prompt / context for the next call; don't disguise it as something the user typed.

### 7.8 Keeping long conversations and documents within budget

| Problem | Fix |
|---|---|
| Long chat near the limit | **Summarize older turns, keep recent turns word-for-word**, plus the case-facts block. A plain **sliding window** (keep only the last N turns) is simple but silently drops early facts — pair it with a summary/case-facts block |
| History across several sessions | **Progressive summaries** that record conclusions/decisions explicitly + recent turns word-for-word (not cutting off history, not replacing the conversation with RAG search) |
| Search (RAG) results piling up | Keep only the last few queries' results (sliding window); protect the conversation history |
| Long document, facts scattered | **Chunk → extract per chunk → merge & remove duplicates** |
| Exact details from earlier long material (statistics, sample sizes, figures) lost to summarizing | **Extract them into a structured key-facts store** and add them when needed — not "better summaries", not keeping whole raw sections in context forever, not raw-section retrieval |
| Failures only near the context limit | Count **everything**: system prompt + **tool definitions** + messages + document + space reserved for output. Trim or chunk |

> Context budget = system prompt + tool definitions + history + documents + reserved output. Tool definitions **do** use input tokens.

### 7.9 Exploring a large codebase (context degradation)

- **Symptom:** in a long session the model gives inconsistent answers and talks about **"typical patterns"** instead of the specific classes it found earlier.
- Fixes:
  - a **scratchpad file** of key findings (re-read for later questions),
  - **subagents** for specific questions ("find all test files", "trace refund-flow dependencies") while the main agent coordinates,
  - **summarize one phase's findings before starting subagents for the next phase**, and pass that summary in,
  - **`/compact`** when the context fills up with long discovery output,
  - crash recovery via per-agent **state exports + manifest**.

### 🧪 D5 scenario drill

| Problem | Best answer |
|---|---|
| After 40 turns, the agent quotes the wrong refund amount | Persistent case-facts block included every turn |
| Report says "no data found" for a region because the API timed out | Subagent returns a structured failure + partial results; coordinator reports the gap |
| Two sources give different market sizes | Show both with sources and dates |
| 98% extraction accuracy overall, but the finance team still finds errors | Check accuracy per document type; send weak types to human review |
| Agent calls the same search 15 times | Loop detection + iteration cap + escalate |
| Chatbot forgets the user's name after 3 turns | App isn't resending the message history (the API is stateless) |
| Agent follows a tone rule early, ignores it by turn 30 | Reminder of the rule in user turns |
| 300-page contract, facts scattered | Chunk → extract → merge/remove duplicates |
| Pipeline crashed at document 12 of 28 | Per-agent structured state exports + coordinator manifest |

---

## 8. Scenario cheat sheets (the six stories)

Each scenario below shows its setup in *italics*, then the ideas most often tested in it.

### 🎧 S1 — Customer Support Resolution Agent (D1, D2, D5)
*An Agent SDK agent with MCP tools `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`; handles returns, billing disputes, account issues. Target: **80%+ first-contact resolution** (solved without a human) while knowing when to escalate.*
- Identity-check **gate** in code before account actions.
- Refund limits enforced by a **PreToolUse hook**, not the prompt.
- Real lookup tools, no made-up IDs.
- Explicit "talk to a human" → escalate now, with a structured handoff.
- Case-facts block for long conversations.
- Structured errors: "lookup failed" ≠ "no orders".

### 💻 S2 — Code Generation with Claude Code (D3, D5)
*A team uses Claude Code for writing code, refactoring, debugging and documentation; custom slash commands, CLAUDE.md, plan mode vs direct execution.*
- Project CLAUDE.md for team conventions; `.claude/rules/` for file-type rules.
- Plan mode for large changes; Explore subagent to read the codebase without bloating context.
- Fresh session (or summary) when the context is mostly out of date or overloaded; **resume + "these files changed"** when only a few files changed.
- Iteration patterns: interview first, tests first, 2–3 concrete input/output examples; **related issues in one message, independent issues one at a time**.
- Scratchpad file for long exploration; Grep for entry points → Read to follow imports.
- `/memory` first when CLAUDE.md seems ignored; `@file` in the prompt for one-off examples.

### 🔬 S3 — Multi-Agent Research System (D1, D2, D5)
*An Agent SDK coordinator delegates to 4 specialists: **web search**, **document analysis**, **synthesis**, **report generation** → complete, cited reports.*
- Split by sub-question; parallel subagents; complete briefs.
- Synthesizer uses **only** subagent findings that have sources.
- Sources preserved; conflicts shown.
- Subagent failures reported with partial results.

### 🛠️ S4 — Developer Productivity with Claude (D2, D3, D1)
*Built with the **Claude Agent SDK**: helps engineers explore unfamiliar codebases, understand legacy systems, generate boilerplate and automate repetitive tasks. Uses built-in tools (**Read, Write, Edit, Bash, Grep, Glob**) + MCP servers.*
- Grep to find entry points → Read to follow imports (don't read everything up front); trace wrapper modules by listing exported names, then grepping each.
- Explore subagent / scratchpad / `/compact` for long discovery; Edit fails on non-unique text → Read + Write.
- MCP tool descriptions detailed enough that the agent prefers them over built-in Grep.
- Shared things in the repo (`.claude/commands`, `.claude/skills`, `.mcp.json`); personal things in `~/.claude`.
- Secrets via `${ENV_VAR}`.
- Glob vs Grep; only the needed tools for subagents.
- `.claude/rules/` (a path pattern can identify the files) vs per-package `CLAUDE.md` + `@imports` (no path pattern can).
- Existing MCP servers for standard systems; resources as catalogs; all servers' tools available at once.

### 🔁 S5 — Claude Code for Continuous Integration (CI/CD) (D3, D4)
*Automated code reviews, test generation and PR feedback. Design prompts for **actionable feedback** and **few false positives**.*
- `claude -p` + `--output-format json` (+ `--json-schema`); restricted tools.
- Independent reviewer session; per-file + cross-file passes.
- Batch API only for non-blocking jobs (nightly), never pre-merge checks.
- `--append-system-prompt(-file)` over `--system-prompt`; `--bare` for repeatable runs; `--max-turns` / `--max-budget-usd` for limits.
- Huge PR hitting `max_tokens` → split the input, merge findings. Separate prompts per review concern; two-stage find-then-filter.
- Managed Code Review (GitHub App) → skip rules in `REVIEW.md`.

### 📄 S6 — Structured Data Extraction (D4, D5)
*Extract data from unstructured documents, validate it with JSON schemas, keep accuracy high, handle edge cases gracefully, and feed downstream systems.*
- Tool use + JSON schema; nullable fields; `"other"` + detail.
- Code validation + retry with the specific error; no retry for missing information.
- Batch API for bulk; `custom_id`; resubmit failures only.
- Accuracy per document type; human review for low confidence.
- `null` for a single missing value, `[]` for empty lists, `"unclear"` for unclear values, all values for amendments, stated vs calculated totals.
- Batch deadline = wait before submitting + 24h.

---

## 9. Master trap list (wrong answers that sound right)

| ❌ Trap | ✅ Why it's wrong / what's right |
|---|---|
| "Add stronger wording to the system prompt" for a must-hold rule | Use a hook, gate or schema |
| "Ask Claude to rate its confidence and escalate below 0.7" | Self-reported confidence isn't reliable; use policy/validation rules |
| "Use a model with a bigger context window" | Doesn't fix lost-in-the-middle or summary loss; use a case-facts block |
| "Subagents can see the coordinator's conversation" | They can't; pass context explicitly |
| "Use the Batch API for the PR pre-merge check" | Up to 24h wait; use the real-time API |
| "Run Claude Code interactively in CI" | Use `-p` |
| "Retry until extraction succeeds" | Missing info won't appear; limit retries, send to a human |
| "Give one agent all 20 tools for flexibility" | Worse tool choice; limit tools per agent |
| "Escalate because the customer sounds frustrated" | Escalate on explicit request / policy / no progress |
| "Return an empty list when the API fails" | Return a structured error, different from empty |
| "Fine-tune the model" | Almost never the answer on this exam |
| "Put the team rule in my ~/.claude/CLAUDE.md" | User-level isn't shared; use the project CLAUDE.md |
| "A hook that sets a flag" when you can change the tool itself | Put the rule **inside the tool** (closest to the action) |
| "Make the list field nullable" for "none stated" | Lists → empty array `[]`; `null` is for single values |
| "Always start fresh after any change" | A few known changes → resume + tell it what changed |
| "Return retryable errors so the agent retries timeouts" | Temporary-error retries belong **inside the tool** with backoff |
| "Split overlapping tools across subagents" | Overlap → better descriptions / rename (merge if truly the same job); overload → split / tool search |
| "One schema with if/then conditions for each operation" | One tool per operation |
| "Store a session_id so Claude remembers" | The API is stateless; resend the full history |
| "Ask the user 4 clarifying questions" | State assumptions and proceed, or ask **one** question |
| "Write a step-by-step script for the subagent" | Give goal + criteria + context + output format |
| "Replace the system prompt with `--system-prompt`" | Use `--append-system-prompt` to keep the defaults |
| "Use the CI job timeout to cap cost" | `--max-turns` / `--max-budget-usd` |
| "Build a custom MCP server for Jira" | Use the existing one |
| "Raise max_tokens" for a giant review | Split the input, merge the results |
| "Add confidence scores so it stops inventing values" | Nullable / `[]` / `"unclear"` options stop invention |
| "Cap the reviewer at 5 findings" | Arbitrary limits hide issues; use explicit criteria |
| "Run 3 review passes, flag only issues found by 2 of 3" | Majority voting **hides real bugs** that are caught only sometimes; split into per-file + cross-file passes |
| "Require developers to split PRs into 3–4 files" | Pushes the problem onto people; fix the review design |
| "A routing classifier enables only some tools per request" | Fixes which tools are *available*, not the *order* they're used in; use a programmatic prerequisite |
| "Train a classifier to predict escalation" | Over-engineered before trying explicit criteria + few-shot |
| "Sentiment analysis triggers escalation" | Mood ≠ how hard the case is |
| "`CLAUDE_HEADLESS=true`", "`--batch` flag", "`< /dev/null`" | Don't exist / don't work — use `-p` |
| "Define commands in `.claude/config.json`" or in CLAUDE.md | Doesn't exist; commands live in `.claude/commands/` |
| "Put conventions in skills so they apply automatically" | Skills are on-demand; automatic path-based conventions = `.claude/rules/` globs |
| "Escalate after investigating first" when the customer explicitly asks for a human | Do it immediately |
| "Pick the most recent account" when a lookup returns several customers | Ask for more identifying details |
| "Give the synthesis agent all the web-search tools" | A narrow `verify_fact` tool; complex checks via the coordinator |
| "Return a generic 'search unavailable' after retries" | Return structured context: failure type, query, partial results, alternatives |
| "Self-review with extended thinking" | An independent instance without the writer's reasoning |
| "Put findings in a shared memory store for the next agent" | Pass them **directly in the next agent's prompt** |

---

## 10. Tie-breakers (when two options both look "right")

| If two options compete… | Pick | Because |
|---|---|---|
| Better tool **descriptions** vs **server-side rejection**, and the question asks what improves **tool selection** | Descriptions | Server validation is the safety net, not the selection fix. (If the question asks to *guarantee* a forbidden action never happens → code) |
| "Root cause" of the agent inventing IDs: tool description vs server validation | Tool description (says where the ID must come from) | Server validation is the safety net; the description fixes the cause |
| Helping Claude **understand** what values to pass: parameter descriptions vs schema/strict | Parameter descriptions | Schema/strict *guarantees* shape; descriptions explain *meaning* |
| A tool error saying "please escalate" vs **code that blocks the action AND starts the escalation** | Code blocks + escalates | An error message still leaves escalation up to the model |
| Agent wastes turns retrying a **business** error: tool retries internally vs structured error `retryable: false` + customer-friendly message | `retryable: false` structured error | In-tool retry only helps temporary errors |
| Force the tool on the **first call** then `auto`, vs force it on **every** call | First call forced, later turns `auto` | Forcing every call blocks the follow-up tools. The order of tools in the list has **no** priority effect |
| `defer_loading` tool search vs a combined `find_and_execute` super-tool | Tool search | Super-tools hide what happens and remove the model's step-by-step choice |
| Accuracy drops near the window and the numbers given add up close to the limit: "total budget" vs "effective attention" | Total budget (system + tool definitions + document + output) | "Effective attention" is the answer when quality drops **well below** the limit |
| Why the writing session reviews its own code badly: "context full" vs "keeps its own reasoning" | **Keeps its own reasoning/assumptions**, so it doesn't question its decisions | That's why a fresh, independent session is better |
| Prefill vs a "never start with 'Certainly'" instruction | Prefill | It sets the first words directly; "don't say X" is unreliable |
| Drift in long chats: "the assistant's own replies dilute the prompt" vs "attention naturally fades each turn" | The conversation content (especially the assistant's generic replies becoming a pattern it copies) | It's not a built-in fade per turn; it can happen even in short chats |
| Summarize old + keep recent word-for-word (hybrid) vs an extra summarizer call every turn | Hybrid | Summarizing every turn adds a call and delay each turn and still loses detail |
| Users give up because of friction: "one question per turn" vs "state assumptions + offer to adjust" | State assumptions + offer to adjust | Asking still adds turns |
| Request is unclear but context makes it clear: "ask one combined question" vs "state assumptions and proceed" | State assumptions and proceed | Ask only when context can't tell you and the meanings lead to different actions |
| Passing earlier findings to the next agent: "shared memory store" vs "directly in its prompt" | Directly in its prompt (the coordinator passes them) | Subagents share no memory; shared stores are only for very large scale |
| Batch with a 30h SLA: one end-of-day batch vs more frequent batches | More frequent batches (e.g. every 4h) | Wait time + 24h must fit inside the SLA |
| Better test generation "in the first place": standards + fixtures + good/bad test examples in CLAUDE.md vs a second scoring/filter pass | CLAUDE.md context | Fix the input; a filter pass adds delay and doesn't improve generation |
| Context degrading mid-investigation with several separate open questions: `/clear` + scratchpad vs **give each question to a subagent** | Subagents; the main agent coordinates | Each question gets a clean context; the main context stays small |
| Returning customer whose earlier **tool results are now out of date**: resume + re-call tools vs **new session + structured summary + fresh calls** | New session + summary | Old results left in the history keep misleading the agent. (Resume + "these files changed" is for when most context is still valid) |
| Precise details (statistics, sample sizes) lost to summarizing: better summaries / raw sections in context / raw retrieval vs **structured key-facts store** | Key-facts store | Same idea as the case-facts block |
| Guarantee formatting on every edited file: Stop hook with a prompt check vs **PostToolUse `Edit\|Write` command hook running the formatter** | PostToolUse command hook | Prompt-based checks are the model's judgement |
| Better descriptions vs merging vs a routing layer, for similar tools with **very short descriptions** | **Expand descriptions first** (official sample question) | Few-shot adds tokens without fixing the cause; a keyword routing layer is over-engineered; merging is more effort than a first step |
| Merge overlapping tools vs "one tool per operation" | Overlap of the **same job** → merge (an action parameter is fine). Split only when different operations need **different required parameters** | Both rules hold; read which problem the question describes |

---

## 11. How to attack a question (exam technique)

1. **Name the real problem** in one word: reliability? safety? cost? speed? accuracy? context?
2. **Cross out** options that: rely on prompt wording for hard rules, add unnecessary complexity, or don't touch the root cause.
3. From what's left, choose the **simplest structural fix**.
4. Every question has **one** correct answer and three believable wrong ones (written to catch half-knowledge). You must answer each question before moving on — never leave one blank; flag it and come back if allowed.
5. ~2 minutes per question. Stuck for 2.5 minutes → flag, move on, come back later.

---

## 12. Last-hour flash review (read this right before the exam)

1. MUST → code. SHOULD → prompt.
2. Loop on `stop_reason`: `tool_use` continue, `end_turn` stop.
3. Subagents = contractors: hand over a full brief.
4. Escalate on explicit request (immediately), policy gap/exception, or no progress. Frustrated but not asking → offer to resolve first. Several matches → ask for identifiers. Not on mood or self-confidence.
5. Project CLAUDE.md is shared, user CLAUDE.md is personal; `.claude/rules/` for globs.
6. Plan mode for big/risky; direct for small/clear.
7. CI = `claude -p` + `--output-format json` + fresh reviewer session.
8. Guaranteed JSON → tool use + schema + `tool_choice`; nullable fields stop invention.
9. Validate in code; retry with the specific error; don't retry missing info.
10. Batch = 50% cheaper, ≤24h, never for blocking work; `custom_id`.
11. Tool descriptions say WHEN to use. Split read vs destructive tools.
12. Structured errors: category + retryable + message; empty ≠ failed.
13. Glob = file names; Grep = text inside files.
14. MCP: tools (model), resources (app), prompts (user). `.mcp.json` + `${ENV}`.
15. Case-facts block; key info at top/bottom; trim tool output.
16. Provenance: keep claim → source; show conflicts.
17. Subagent failures: report what failed + partial results.
18. Enforcement ladder: inside the tool > hook > after-loop code > prompt.
19. Overlapping tools → better descriptions / rename / merge; too many tools → split / tool search. One tool per operation; atomic check-and-act; IDs not prose.
20. Temporary-error retries inside the tool; validation errors back to the agent. MCP: unknown tool / malformed request = JSON-RPC error; runtime failure and bad arguments = `isError` (model can correct itself).
21. `null` single, `[]` list, `"unclear"` unclear, `"other"` + detail. Capture all amended values. Stated vs calculated totals.
22. Explicit instruction for listable checks; few-shot for judgement; one general principle beats 30 if-thens.
23. Split prompts per concern; two-stage find-then-filter; split input when `max_tokens` hits.
24. Unclear request: assume + state + proceed; or ONE question; confirm before irreversible actions.
25. API is stateless: resend system + full history; no session_id; reminders fight drift.
26. Summarize old turns, keep recent word-for-word; chunk long docs; count tool definitions in the budget.
27. Resume + "these files changed" vs fresh + summary. `--continue` = latest, `--resume <name>` = specific.
28. `--append-system-prompt` (keep defaults), `--bare`, `--max-turns`, `--max-budget-usd`, `/memory`.
29. Path rules → `.claude/rules/`; package-chosen standards → per-package CLAUDE.md `@imports`; one-off → `@file` in the prompt; managed review → `REVIEW.md`.
30. Subagent brief = goal + context + criteria + output format; analyst reports structured gaps; crash → state exports + manifest.

---

## 13. Official exam guide alignment (v1.2, effective December 2026 · exam code CCAR-F)

> Everything below comes from Anthropic's official exam guide **v1.2** (the version exams are delivered against; it replaced v0.2). If anything elsewhere in this guide seems to disagree, **this section wins**.

### 13.1 Exam facts

| Item | Official detail |
|---|---|
| Questions / time | 60 questions · 120 minutes |
| Format | **Scenario-based multiple-choice items** (v1.2 wording). All official sample questions have 4 options with 1 correct; v0.2 also stated "one correct, three incorrect" and that you must answer before moving on. Plan for single-best-answer, and never leave a question blank |
| Exam code | **CCAR-F** |
| Structure | 4 scenarios picked at random from 6 |
| Scoring | **Criterion-referenced** (a fixed standard set by experts, not a curve) · scaled 100–1,000 · pass mark **720** · report = pass/fail + scaled score **+ percent correct per domain** (domain % doesn't decide pass/fail) |
| Fee / validity | **$125 USD** · valid **12 months** |
| Delivery | Online proctored or test center |
| Target candidate | Solution architect with ~6+ months hands-on with the Claude API, Agent SDK, Claude Code and MCP |

### 13.2 Official domain numbering

D1 Agentic Architecture & Orchestration **27%** · D2 Tool Design & MCP Integration **18%** · D3 Claude Code Configuration & Workflows **20%** · D4 Prompt Engineering & Structured Output **20%** · D5 Context Management & Reliability **15%**.

### 13.3 Scenarios and their main domains

| # | Official name | Main domains |
|---|---|---|
| 1 | Customer Support Resolution Agent (Agent SDK; MCP tools `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`; 80%+ first-contact resolution) | D1, D2, D5 |
| 2 | Code Generation with Claude Code (slash commands, CLAUDE.md, plan vs direct) | D3, D5 |
| 3 | Multi-Agent Research System (coordinator → web search, document analysis, synthesis, report generation) | D1, D2, D5 |
| 4 | Developer Productivity with Claude (Agent SDK; built-in Read/Write/Bash/Grep/Glob + MCP; explore codebases, legacy systems, boilerplate) | D2, D3, D1 |
| 5 | Claude Code for Continuous Integration (reviews, test generation, PR feedback; actionable, few false positives) | D3, D4 |
| 6 | Structured Data Extraction (JSON-schema validation, edge cases, downstream integration) | D4, D5 |

### 13.4 Task-statement checklist (tick each when you can explain it in your own words)

**D1 — Agentic Architecture & Orchestration**
- [ ] 1.1 Agent loop: continue on `stop_reason: "tool_use"`, stop on `"end_turn"`; append tool results to history; anti-patterns = parsing text for "done", iteration cap as the main stop, "has text" = done. Model-driven vs pre-configured decision trees. → §3.1
- [ ] 1.2 Hub-and-spoke: coordinator handles all communication, errors, routing; subagents have separate context; coordinator picks subagents **dynamically by how complex the query is**; too-narrow decomposition → missing coverage; split scope to avoid duplication; iterative refinement (check the synthesis for gaps → re-delegate → re-synthesize). → §3.3, 3.4, 3.9
- [ ] 1.3 `Task` tool spawns subagents; `allowedTools` must include `"Task"`; context must be passed **explicitly in the prompt**; `AgentDefinition` (description, system prompt, tool restrictions); `fork_session`; pass complete earlier findings; structured content vs metadata (URLs, document names, page numbers); parallel = multiple Task calls in one response; give goals + quality criteria, not step-by-step procedures. → §3.3, 3.8
- [ ] 1.4 Programmatic enforcement vs prompt guidance; prompts have a **non-zero failure rate**; prerequisite gates (block `process_refund` until `get_customer` returns a verified ID); split multi-concern requests and investigate in parallel; structured handoff (customer ID, root cause, refund amount, recommended action) for humans **without transcript access**. → §2, 2.1, 3.3, 3.6
- [ ] 1.5 Hooks: PostToolUse transforms results (normalize Unix/ISO 8601/status codes); interception hooks block policy violations (refund > $500) and redirect to escalation; hooks = deterministic, prompts = probabilistic. → §3.5
- [ ] 1.6 Prompt chaining (fixed sequential passes, e.g. per-file then cross-file) vs dynamic adaptive decomposition (open-ended investigation: map structure → find high-impact areas → prioritized plan that adapts). → §3.2, 3.10
- [ ] 1.7 `--resume <session-name>`; `fork_session` for diverging branches; tell a resumed session **which files changed**; fresh session + structured summary beats resuming with out-of-date tool results; resume when the earlier context is mostly valid. → §3.7

**D2 — Tool Design & MCP Integration**
- [ ] 2.1 Descriptions are the **main** selection mechanism; include input formats, example queries, edge cases, boundaries; overlapping descriptions misroute; system-prompt keywords can create unintended tool associations; rename to remove overlap; split generic tools into purpose-specific ones. → §4.1, 4.3
- [ ] 2.2 MCP `isError`; error categories transient / validation / business / permission; generic "Operation failed" blocks recovery; `errorCategory`, `isRetryable`, human-readable description; `retriable: false` + customer-friendly text for business rules; local recovery in subagents, pass on only unresolved errors with partial results; access failure ≠ valid empty result. → §4.2
- [ ] 2.3 18 tools vs 4–5 degrades selection; out-of-role tools get misused; scoped access + limited cross-role tools (`verify_fact`); constrained tools (`load_document` vs `fetch_url`); `tool_choice` auto / any / forced; force a tool **first**, then follow-ups in later turns; `"any"` guarantees a tool call instead of text. → §4.3, 4.4, 6.3
- [ ] 2.4 `.mcp.json` (project, shared) vs `~/.claude.json` (user, personal/experimental); `${ENV_VAR}` expansion; all servers' tools discovered at connection and available together; resources expose content catalogs; better MCP descriptions so the agent doesn't fall back to Grep; community servers (e.g. Jira) over custom. → §4.5, 5.7
- [ ] 2.5 Grep = content search; Glob = path patterns (`**/*.test.tsx`); Read/Write = whole file; Edit = targeted change using unique text; Edit fails → Read + Write; Grep entry points → Read imports step by step; wrapper modules → list exports then grep each. → §4.6, 5.10

**D3 — Claude Code Configuration & Workflows**
- [ ] 3.1 **(v1.2)** Settings **permission rules** and **hooks** = enforced configuration; choose CLAUDE.md (preference) vs permission rule (prohibition) vs hook (must run every time). → §5.5
- [ ] 3.1 Hierarchy user (`~/.claude/CLAUDE.md`) / project (`.claude/CLAUDE.md` or root) / directory; user-level isn't shared; `@import` per package by maintainers; `.claude/rules/` topic files instead of one big CLAUDE.md; `/memory` to check loaded files. → §5.1, 5.9
- [ ] 3.2 `.claude/commands/` (project, version-controlled) vs `~/.claude/commands/` (personal); `.claude/skills/<name>/SKILL.md` frontmatter `context: fork`, `allowed-tools`, `argument-hint`; personal skill variants in `~/.claude/skills/` with different names; skills (on-demand) vs CLAUDE.md (always loaded). → §5.3
- [ ] 3.3 `.claude/rules/` YAML `paths:` globs load rules only for matching files; better than directory CLAUDE.md for conventions spread across folders. → §5.2
- [ ] 3.4 Plan mode = large-scale, several valid approaches, architectural, multi-file (microservices, 45+ file migration); direct = clear, contained (single-file fix with stack trace, one validation check); Explore subagent keeps long discovery separate; plan then execute. → §5.4
- [ ] 3.5 2–3 concrete input/output examples; tests first then share failures; interview pattern (surfaces cache invalidation, failure modes); **related issues in one message, independent issues one at a time**; specific test case for edge cases (e.g. nulls in migration scripts). → §5.10
- [ ] 3.6 **(v1.2)** `--max-turns` / `--max-budget-usd` so Claude Code itself stops runaway CI runs; `--system-prompt` (replace) vs `--append-system-prompt` (extend); **`REVIEW.md`** = repo instructions for code review only (what to flag/skip). → §5.8, 5.9
- [ ] 3.6 `-p`/`--print`; `--output-format json` + **`--json-schema`** for machine-parseable findings posted as inline PR comments; CLAUDE.md gives CI context (testing standards, fixtures, review criteria); independent review instance; include earlier findings → report only new/unaddressed; **provide existing test files** so generated tests don't duplicate covered scenarios. → §5.6, 5.8

**D4 — Prompt Engineering & Structured Output**
- [ ] 4.1 Explicit categorical criteria beat "be conservative"/"high-confidence only"; false positives erode trust; temporarily disable noisy categories; severity levels defined with code examples. → §6.1
- [ ] 4.2 Few-shot = most effective for consistent format when instructions alone are inconsistent; shows unclear cases; generalizes to new patterns; reduces hallucination in extraction (informal measurements, varied structures); 2–4 targeted examples showing **why** one action beats the alternatives. → §6.2, 6.7
- [ ] 4.3 Tool use + JSON schema = most reliable structured output; auto/any/forced; strict schemas stop syntax errors, not semantic ones; required vs optional; enum + `"other"` + detail; `"unclear"`; nullable to prevent invention; normalization rules in the prompt. → §6.3
- [ ] 4.4 Retry with specific error feedback (document + failed extraction + error); retries fail when the info is absent; `detected_pattern` field for dismissal analysis; semantic vs syntax errors; `calculated_total` vs `stated_total`, `conflict_detected`. → §6.4
- [ ] 4.5 Batches: 50% cheaper, ≤24h, no latency SLA, no multi-turn tool calling, `custom_id`, polling; sync API for blocking pre-merge, batch for overnight/weekly; submission frequency from the SLA (4h windows for a 30h SLA); resubmit only failures with fixes (chunking); refine prompts on a sample first. → §6.5
- [ ] 4.6 Self-review is weak (the model keeps its reasoning); an independent instance beats self-review instructions and extended thinking; per-file + cross-file passes; verification pass with confidence per finding for routing. → §5.6, 7.5

**D5 — Context Management & Reliability**
- [ ] 5.1 **(v1.2)** **Sliding windows** over conversation history and retrieved results; **tool definitions use context**. → §7.8
- [ ] 5.1 Progressive summarization loses numbers, dates, customer expectations; lost in the middle; tool results bloat context (40 fields vs 5); pass the complete history each request; case-facts block; per-issue structured section; trim tool output; key-findings summary first + section headers; subagents include metadata; upstream agents return structured data for small downstream budgets. → §7.1, 7.2, 7.7
- [ ] 5.2 Escalate on explicit request (immediately), policy exceptions/gaps, no progress; not sentiment or self-confidence; frustrated-but-capable → offer to resolve, escalate if repeated; policy silent/unclear → escalate; several matches → ask for identifiers; explicit criteria + few-shot in the system prompt. → §3.6
- [ ] 5.3 Structured error context (failure type, attempted query, partial results, alternatives); access failure vs valid empty; generic statuses hide context; silent suppression and stopping the whole workflow are both anti-patterns; local recovery first; synthesis with coverage notes. → §7.3
- [ ] 5.4 Context degradation ("typical patterns"); scratchpad files; subagent delegation; phase summaries passed into the next phase; crash-recovery manifests; `/compact`. → §7.9, 3.10
- [ ] 5.5 Overall accuracy hides weak segments; stratified random sampling; per-field confidence calibrated on labeled validation sets; validate by document type and field before automating; send low-confidence/unclear items to humans. → §7.5
- [ ] 5.6 Source links lost in summarizing; structured claim-source mappings kept through synthesis; label conflicts with sources (don't pick one); require dates to avoid false contradictions; established vs disputed sections; present content by type (financial tables, news prose, technical lists). → §7.4

### 13.5 Official sample questions — the lessons

| # | Scenario | Situation | Right move | Why the others fail |
|---|---|---|---|---|
| 1 | Support | 12% of cases skip `get_customer` and look up orders by name | **Programmatic prerequisite** blocking `lookup_order`/`process_refund` until a verified customer ID exists | Prompt/few-shot = probabilistic; a routing classifier fixes availability, not order |
| 2 | Support | Agent calls `get_customer` for order questions; both tools have one-line descriptions | **Expand the descriptions** (inputs, examples, edge cases, boundaries) | Few-shot adds tokens without fixing the cause; routing layer over-engineered; merging is more than a first step |
| 3 | Support | 55% first-contact resolution; escalates easy cases, handles policy exceptions itself | **Explicit escalation criteria + few-shot** in the system prompt | Self-confidence poorly calibrated; classifier over-engineered; sentiment ≠ complexity |
| 4 | Code gen | Team-wide `/review` command | **`.claude/commands/`** in the repo | `~/.claude/commands/` is personal; CLAUDE.md isn't for commands; `.claude/config.json` doesn't exist |
| 5 | Code gen | Monolith → microservices | **Plan mode** first | Direct execution risks rework; the complexity is already known |
| 6 | Code gen | Conventions per area; tests spread everywhere | **`.claude/rules/` + YAML glob paths** | Root CLAUDE.md relies on inference; skills need to be invoked; directory CLAUDE.md can't follow scattered files |
| 7 | Research | Report covers only visual arts; logs show 3 visual-arts subtasks | **Coordinator decomposition too narrow** | The downstream agents did their assigned work correctly |
| 8 | Research | Web search subagent times out | **Structured error context**: failure type, query, partial results, alternatives | Generic status hides context; empty-as-success hides the failure; stopping everything is unnecessary |
| 9 | Research | Synthesis needs fact-checks; 85% are simple | **Scoped `verify_fact` tool** for simple checks; complex ones via the coordinator | Batching creates blocking dependencies; all search tools over-provisions; speculative caching unreliable |
| 10 | CI | Pipeline hangs waiting for input | **`claude -p "…"`** | `CLAUDE_HEADLESS`, `--batch` don't exist; `/dev/null` redirect isn't the fix |
| 11 | CI | Move a blocking pre-merge check + an overnight report to Batches | **Batch only the overnight report** | No latency SLA for blocking work; ordering is solved by `custom_id`; a fallback adds complexity |
| 12 | CI | 14-file PR gets an inconsistent, contradictory review | **Per-file passes + a cross-file integration pass** | Making devs split PRs shifts the burden; a bigger context ≠ better attention; 2-of-3 voting hides real bugs |

### 13.6 Technologies the exam may name

**v1.2 adds:** Claude Code enforcement & CI/CD controls (settings permissions, hooks, turn & spend limits, system-prompt flags, `REVIEW.md`); context optimization including sliding windows and tool-definition size.

**Full list:** Agent SDK (AgentDefinition, agent loop, `stop_reason`, hooks, Task tool, `allowedTools`) · MCP (servers, tools, resources, `isError`, `.mcp.json`, env expansion) · Claude Code (CLAUDE.md hierarchy, `.claude/rules/` paths, `.claude/commands/`, `.claude/skills/` + `context: fork` / `allowed-tools` / `argument-hint`, plan mode, `/memory`, `/compact`, `--resume`, `fork_session`, Explore subagent) · CLI (`-p`, `--output-format json`, `--json-schema`) · Claude API (`tool_use`, `tool_choice`, `stop_reason`, `max_tokens`, system prompts) · Message Batches (50%, 24h, `custom_id`, polling, no multi-turn tools) · JSON Schema (required/optional, enums, nullable, "other" + detail, strict mode) · **Pydantic** (schema + semantic validation, validation-retry loops) · built-in tools · few-shot · prompt chaining · context management (token budgets, progressive summarization, lost in the middle, scratchpads) · sessions · confidence calibration and stratified sampling.

### 13.7 Out of scope — don't spend time here

Fine-tuning/training · API authentication, billing, account management · deep language/framework specifics · deploying/hosting MCP servers · Claude internals, training, weights · Constitutional AI / RLHF · embeddings and vector DB internals · computer use · vision · streaming / SSE · rate limits, quotas, **pricing calculations** · OAuth, key rotation · cloud-provider configs · benchmarks · **prompt caching details beyond knowing it exists** · tokenization specifics.

> So: §6.6 (prompt caching) and the prefill note in §6.8 are background only — expect at most an option that mentions them.

### 13.8 Official hands-on exercises (do them if you have time)

1. **Support agent:** 3–4 MCP tools (two deliberately similar), `stop_reason` loop, structured errors (`errorCategory`, `isRetryable`), a hook blocking over-limit actions → escalation, multi-concern messages.
2. **Team Claude Code setup:** project CLAUDE.md, `.claude/rules/` with `paths:` globs, a skill with `context: fork` + `allowed-tools`, `.mcp.json` with `${ENV}` plus a personal server in `~/.claude.json`, plan vs direct on three task sizes.
3. **Extraction pipeline:** schema with required/optional/nullable + "other" enum, Pydantic validation-retry loop, varied-format few-shot, 100-document batch with `custom_id` failure handling and SLA math, per-field confidence routing and per-type accuracy.
4. **Research pipeline:** coordinator with `"Task"` in `allowedTools`, parallel Task calls in one response, claim/evidence/source/date structured findings, simulated timeout with structured error + coverage gaps, conflicting statistics kept with attribution in established vs disputed sections.

### 13.9 Exam policies (v1.2)

| Topic | Rule |
|---|---|
| Registration | Anthropic Partner Academy → Register → Pearson VUE (online OnVUE or test center); partner discount applied at checkout |
| Cancel / reschedule | OnVUE up to **1 hour** before; test center up to **48 hours** before. Later = fee lost. Rescheduling keeps your price; refunds take 7–10 business days (support: certifications-support@anthropic.com) |
| ID | Valid, unexpired government photo ID; the name must match your registration **exactly**. You can edit your name once yourself; test-center name changes must be made ≥24h ahead |
| Accommodations | Request and get approval from Pearson VUE **before** scheduling |
| Retakes | Wait **14 days** after the 1st fail, **30** after the 2nd, **90** after the 3rd; max **4 attempts per rolling 12 months**; fee per attempt |
| No-show / late | Fee lost; you must re-register |
| Conduct | Stay on camera (online), clear desk, no phones/smart watches/smart glasses/headphones/notes, no talking, no copying content. Misconduct → result cancelled, credential revoked, future ban |
| NDA | Must accept before starting; declining ends the session with no refund |
| Validity / renewal | 12 months. On-time renewal = **free, non-proctored** assessment on Partner Academy; lapsed = retake the full exam at full fee |
| Appeals | Within **14 days** via Pearson VUE; question content and the pass mark can't be appealed |

---

## 14. Resource links

**Official**
- Exam registration & official guide (Partner Academy): https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification
- Anthropic Academy course catalog: https://anthropic.skilljar.com/
- Building with the Claude API: https://anthropic.skilljar.com/claude-with-the-anthropic-api
- Introduction to Model Context Protocol: https://anthropic.skilljar.com/introduction-to-model-context-protocol
- Claude Code in Action: https://anthropic.skilljar.com/claude-code-in-action
- Partner Academy (partner staff): https://anthropic-partners.skilljar.com/

**Docs** (if a page has moved, start from the docs home)
- Claude docs home: https://platform.claude.com/docs/en/home
- Tool use overview: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- Prompt engineering overview: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
- Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Batch processing: https://platform.claude.com/docs/en/build-with-claude/batch-processing
- Claude Code docs: https://code.claude.com/docs/en/overview
- Model Context Protocol: https://modelcontextprotocol.io/

**Third-party study guides and practice** (useful but unofficial; double-check against the official guide)
- Educative — complete certification guide: https://www.educative.io/blog/claude-certified-architect-certification-guide
- FindSkill — 5 domains explained: https://findskill.ai/blog/claude-certified-architect-5-domains-explained/
- Tutorials Dojo study guide: https://tutorialsdojo.com/ccar-f-claude-certified-architect-foundations-study-guide/
- Scenario walkthroughs: https://claudearchitectcertification.com/scenarios
- Six scenarios as case studies: https://ccaf.uniqus.com/06-scenarios
- Udemy practice tests (paid): https://www.udemy.com/course/claude-certified-architect-foundations-practice-tests/
