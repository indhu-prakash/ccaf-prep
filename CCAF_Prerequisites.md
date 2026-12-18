# CCA-F Prerequisites — Everything to Know Before You Start

> **Who this is for:** complete beginners. You don't need to be a programmer.
> **What it covers:** the basic ideas behind the CCA-F exam — AI models, prompts, tokens, APIs, tools, agents, hooks, MCP, RAG, Claude Code and more — explained in plain English with everyday examples.
> **How to use it:** read it once, top to bottom (about 1.5–2 hours). Then move on to the **CCAF_Quick_Guide.md**, which teaches the exam rules built on these ideas.
>
> Each part ends with a **✅ Check yourself** box. If you can answer those questions in your own words, you're ready for the next part.

---

## Contents

0. [What you need before starting (prerequisites)](#0-what-you-need-before-starting-prerequisites)
1. [AI models (LLMs) and Claude](#1-ai-models-llms-and-claude)
2. [Prompts, tokens and the context window](#2-prompts-tokens-and-the-context-window)
3. [APIs and JSON — how programs talk to Claude](#3-apis-and-json--how-programs-talk-to-claude)
4. [Tools — letting Claude do things](#4-tools--letting-claude-do-things)
5. [Agents and the agent loop](#5-agents-and-the-agent-loop)
6. [Multi-agent systems — coordinators and subagents](#6-multi-agent-systems--coordinators-and-subagents)
7. [Hooks — rules that always run](#7-hooks--rules-that-always-run)
8. [MCP — the universal plug](#8-mcp--the-universal-plug)
9. [RAG — giving Claude your own documents](#9-rag--giving-claude-your-own-documents)
10. [Structured output — getting clean data back](#10-structured-output--getting-clean-data-back)
11. [Claude Code — the AI coding assistant](#11-claude-code--the-ai-coding-assistant)
12. [Software-team basics: git, pull requests, CI/CD](#12-software-team-basics-git-pull-requests-cicd)
13. [Making AI systems reliable](#13-making-ai-systems-reliable)
14. [Cost and speed: batches and caching](#14-cost-and-speed-batches-and-caching)
15. [How it all fits together](#15-how-it-all-fits-together)
16. [Mini glossary (A–Z)](#16-mini-glossary-az)
17. [Your learning path from here](#17-your-learning-path-from-here)

---

## 0. What you need before starting (prerequisites)

You do **not** need to write code for this exam. But you do need to *read* small examples and understand what they mean. Here's the starting kit:

| Skill | How much you need | Quick way to learn it |
|---|---|---|
| **Reading JSON** | Recognize `{ "name": "Ana", "age": 30 }` as a record with two fields | §3 of this file is enough |
| **What an API is** | "A program asks another program for something over the internet" | §3 of this file |
| **Command line basics** | Know that you type commands like `claude -p "hello"` in a terminal | Open a terminal and try `cd`, `ls`/`dir` |
| **Folders and paths** | Understand `~/.claude/settings.json` and `src/app/main.py` | §11 of this file |
| **Git basics** | Know what a repository, a commit and a pull request are | §12 of this file |
| **Reading a little code** | Follow a simple loop or `if` statement in Python or JavaScript | Any free intro tutorial (1–2 hours) |

> 💡 **Strongly recommended:** try Claude yourself. Chat with it at claude.ai, and if you can, install **Claude Code** and ask it to explain a small project. Things you've *used* are much easier to remember than things you've only read about.

---

## 1. AI models (LLMs) and Claude

### What is an LLM?

An **LLM (Large Language Model)** is a computer program trained on huge amounts of text. You give it text, and it writes text back. It can answer questions, summarize, translate, write code and reason through problems.

**Claude** is the LLM made by **Anthropic**. There are several sizes (the families are called Opus, Sonnet and Haiku): bigger models are smarter but slower and more expensive; smaller ones are faster and cheaper.

### How does it "think"?

An LLM writes its answer **one small piece at a time**, each time picking a likely next piece based on everything before it. That's why:

- It's very good with language and patterns.
- It can **sound confident and still be wrong**. Making up a fact, a number or an ID is called **hallucinating**.
- It's **probabilistic**: give it the same instruction 100 times and it will *usually* follow it — but maybe not all 100 times.

> 🔑 **The most important idea for this exam:**
> Normal code is **deterministic** — it does exactly the same thing every time.
> An AI model is **probabilistic** — it *usually* does what you asked.
> So if something **must** always happen (a safety rule, a refund limit), you enforce it with **code**, not by asking the model nicely.

**Everyday example:** asking a new employee "please always check ID before giving out a refund" works *most* of the time. A till that physically won't open without a scanned ID works *every* time. The instruction is a prompt; the till is code.

### What the model knows — and doesn't

- It learned from text up to a certain date (its **training cutoff**). It doesn't automatically know today's news, your company's data or your customer's order.
- It has **no memory between conversations** by itself. Anything it should "remember" has to be sent to it again (see §2 and §3).
- To give it fresh or private information, you either **paste it into the prompt**, give it a **tool** to look it up (§4), or use **RAG** (§9).

> ✅ **Check yourself**
> 1. What does "probabilistic" mean, and why does it matter for safety rules?
> 2. What is a hallucination?
> 3. Name three ways to give Claude information it wasn't trained on.

---

## 2. Prompts, tokens and the context window

### Prompts

A **prompt** is the text you send to the model. In apps there are usually two kinds:

| Kind | What it is | Example |
|---|---|---|
| **System prompt** | Standing instructions set by the app builder: role, rules, tone | "You are a friendly support agent for ACME. Answer only about ACME products." |
| **User message** | What the person types | "Where is my order #1234?" |

The model's reply is called the **assistant message**. A conversation is a list of user and assistant messages taking turns.

**Prompt engineering** means writing prompts that get reliable results. The basics:
- **Be specific.** "Summarize in 3 bullet points for a manager" beats "summarize this".
- **Give examples.** Showing 2–3 worked examples is called **few-shot prompting** ("shots" = examples). It's often the best way to show the format or judgement you want.
- **Separate the parts** with labels or XML-style tags, e.g. `<document>…</document>` and `<instructions>…</instructions>`.

### Tokens

Models don't read words; they read **tokens** — small chunks of text. A token is roughly **¾ of an English word** (so 100 words ≈ 130 tokens).

Tokens matter because:
- **Cost** is charged per token (input tokens you send + output tokens it writes).
- **Limits** are measured in tokens.
- `max_tokens` is a setting that caps **how long the reply can be**. If the reply hits the cap, it's cut off.

### The context window

The **context window** is everything the model can see **in one request**: the system prompt + the conversation so far + any documents + the descriptions of any tools + room for its reply. It has a maximum size (measured in tokens).

```
┌──────────────────── context window (one request) ────────────────────┐
│ system prompt │ tool descriptions │ earlier messages │ documents │ reply │
└──────────────────────────────────────────────────────────────────────┘
```

Two things beginners don't expect:
1. **Bigger isn't automatically better.** In very long inputs, models pay most attention to the **beginning and the end** and can miss details in the middle. This is called **"lost in the middle"**.
2. **Everything counts**, including the tool descriptions. A long conversation slowly crowds out room and attention.

When a conversation gets too long, apps **summarize** older parts. Summaries save space but **lose exact details** (numbers, dates, order IDs). That's why good apps keep important facts in a small fixed block that's sent every time — the Quick Guide calls it a **case-facts block**.

> ✅ **Check yourself**
> 1. What's the difference between a system prompt and a user message?
> 2. Roughly how many tokens is 300 words?
> 3. What is "lost in the middle", and what's one way to work around it?

---

## 3. APIs and JSON — how programs talk to Claude

### What is an API?

An **API (Application Programming Interface)** is a way for one program to ask another program for something. Think of a **restaurant**: you (the program) don't walk into the kitchen; you give your order to the **waiter** (the API), who brings back the food (the response).

Your app talks to Claude through the **Claude API** (also called the **Messages API**). Your app sends a **request** over the internet; Claude sends back a **response**.

### What is JSON?

**JSON** is a simple text format for data that both people and programs can read:

```json
{
  "name": "Ana",
  "age": 30,
  "is_member": true,
  "orders": ["A100", "A101"],
  "address": null
}
```

| You see | It means |
|---|---|
| `{ … }` | An **object** — a record with named fields |
| `"name": "Ana"` | A field called `name` whose value is the **text** "Ana" |
| `30` | A **number** |
| `true` / `false` | A yes/no value (**boolean**) |
| `[ … ]` | A **list** (array) of values; `[]` is an empty list |
| `null` | "No value" |

### What a request to Claude looks like

```json
{
  "model": "claude-…",
  "max_tokens": 1000,
  "system": "You are a helpful support agent for ACME.",
  "messages": [
    {"role": "user", "content": "Where is my order #1234?"}
  ]
}
```

And Claude's response contains the reply plus a **`stop_reason`** — *why* it stopped writing:

| `stop_reason` | Meaning |
|---|---|
| `end_turn` | Claude finished its answer |
| `tool_use` | Claude wants your program to run a tool (see §4) |
| `max_tokens` | The reply hit the length cap and was cut off |

### The API is "stateless"

**Stateless** means Claude remembers **nothing** between requests. Every request must include the **whole conversation so far**. If a chatbot "forgets" what you said 3 messages ago, it's almost always because the app didn't send the history again.

**Everyday example:** it's like phoning a call center where every call reaches a new person. If you want them to know what you said before, you (or your notes) must repeat it each time.

> ✅ **Check yourself**
> 1. In JSON, what's the difference between `[]` and `null`?
> 2. What does `stop_reason: "tool_use"` mean?
> 3. Why does a chatbot built on a stateless API need to resend the conversation?

---

## 4. Tools — letting Claude do things

On its own, Claude can only **write text**. It can't look up an order, send an email or read a database. **Tools** fix that.

A **tool** is a function in *your* program that you describe to Claude. You tell Claude: "here's a tool called `lookup_order`; here's what it does; here's what input it needs". When Claude decides it needs that information, it **asks** your program to run the tool.

### What a tool definition looks like

```json
{
  "name": "lookup_order",
  "description": "Get the status of a customer's order. Use when the customer asks where their order is. Needs the order ID.",
  "input_schema": {
    "type": "object",
    "properties": {
      "order_id": {"type": "string", "description": "The order ID, e.g. A1234"}
    },
    "required": ["order_id"]
  }
}
```

- **name** — what the tool is called.
- **description** — *what it does and when to use it*. **Claude chooses tools mainly by reading these**, so good descriptions matter a lot.
- **input_schema** — what inputs it needs, written as a **JSON Schema** (a description of valid data — see §10).

### How a tool call works (step by step)

```
1. User:   "Where is my order A1234?"
2. Claude: (stop_reason = tool_use) "Please run lookup_order with order_id = A1234"
3. Your code runs lookup_order → gets {"status": "shipped", "eta": "Friday"}
4. Your code sends that back to Claude as a "tool result"
5. Claude: (stop_reason = end_turn) "Your order has shipped and should arrive Friday!"
```

> ⚠️ **Claude never runs the tool itself.** It only *asks*. Your code decides whether and how to run it. That's an important safety point: your code is always in control.

### Good tool design (in one breath)

- **Clear descriptions**: what it does, when to use it, when *not* to.
- **Not too many tools** per agent (a handful, not dozens) — too many and Claude picks the wrong one.
- **No two tools that sound alike** — Claude gets confused.
- **Helpful errors**: when a tool fails, say *what* went wrong and *whether to retry*, not just "error".
- **Separate "look" tools from "change" tools** (e.g. reading an account vs deleting it), and protect the dangerous ones.

> ✅ **Check yourself**
> 1. Who actually runs a tool — Claude or your program?
> 2. What part of a tool definition does Claude rely on most to choose a tool?
> 3. Why is "error" a bad error message?

---

## 5. Agents and the agent loop

### What is an agent?

An **agent** is Claude + tools + a **loop** that lets it work through a task step by step, deciding for itself what to do next.

A single question ("What's the capital of France?") needs no agent. A task like *"Find out why this customer was charged twice and fix it"* needs several steps: look up the customer → look up the orders → check the payments → issue a refund. An agent does those steps, choosing each next step based on what it just found.

### The agent loop

```
        ┌───────────────────────────────────────┐
        ▼                                       │
  Send conversation + tools to Claude           │
        │                                       │
  Look at stop_reason                           │
        ├── "tool_use" → run the tool, add the result to the conversation ──┘
        └── "end_turn" → done, show the answer
```

The loop keeps going while Claude asks for tools, and stops when Claude says it's finished (`end_turn`). Programs usually also set a **maximum number of rounds** as a safety net, so a confused agent can't loop forever.

**Everyday example — the waiter and the chef:** the waiter (your loop) keeps running to the storeroom whenever the chef (Claude) asks for an ingredient (`tool_use`). The waiter only stops when the chef rings the bell to say the dish is ready (`end_turn`) — not when the chef mutters "nearly done".

### Agent or fixed workflow?

| **Workflow** (fixed steps) | **Agent** (decides its own steps) |
|---|---|
| Your code decides the order: step 1 → 2 → 3 | Claude decides what to do next |
| Best when the steps are always the same | Best when the path depends on what's found |
| Cheaper, faster, easier to test | More flexible, but costs more and is harder to predict |
| e.g. read invoice → extract fields → save | e.g. investigate a bug, research a topic |

> 💡 Use the **simplest** approach that works. Many problems need a workflow, not an agent.

### The Claude Agent SDK

An **SDK (Software Development Kit)** is a ready-made toolkit for programmers. The **Claude Agent SDK** gives you the agent loop, tools, subagents, hooks and session handling ready-made, so you don't have to build them from scratch. Several exam scenarios say "built with the Agent SDK".

### Sessions

A **session** is one ongoing conversation with an agent. You can:
- **Resume** it later (continue where you left off),
- **Fork** it (make a copy to try a different approach),
- or **start fresh** (new session, with a short summary of what matters).

> ✅ **Check yourself**
> 1. What three things make up an agent?
> 2. Which `stop_reason` tells the loop to keep going?
> 3. Give one task that suits a fixed workflow and one that suits an agent.

---

## 6. Multi-agent systems — coordinators and subagents

Big jobs can be split among several agents, like a team:

```
                    ┌─────────────┐
                    │ Coordinator │  ← the manager: splits the job, hands out pieces,
                    └──────┬──────┘     collects and combines the results
           ┌───────────────┼───────────────┐
      ┌────▼────┐     ┌────▼────┐     ┌────▼────┐
      │Subagent │     │Subagent │     │Subagent │  ← the workers: each does one piece
      │ search  │     │ analyze │     │  write  │
      └─────────┘     └─────────┘     └─────────┘
```

- The **coordinator** (or **orchestrator**) is the manager agent.
- **Subagents** are worker agents, each given one piece of the job and only the tools it needs.
- Subagents can run **at the same time** (in parallel), which saves time.

> ⚠️ **The big beginner surprise:** subagents **don't share memory**. A subagent knows **only** what the coordinator writes in its instructions. It didn't "hear" anything else.
>
> **Everyday example — the contractor:** you hire a plumber. They didn't hear your two-hour chat about the kitchen. If you just say "fix it like we discussed", they'll guess. You have to give them a written job sheet: the goal, the facts, the limits, and what you want back.

When to use multiple agents: big tasks that split into **independent** parts (e.g. research four different topics). When not to: small tasks — the extra coordination costs more than it saves.

> ✅ **Check yourself**
> 1. What does a coordinator do?
> 2. Can a subagent see the coordinator's conversation?
> 3. What should a good "job sheet" for a subagent contain?

---

## 7. Hooks — rules that always run

A **hook** is a small piece of **your own code** that runs **automatically** at a fixed moment — for example, **just before** a tool runs, or **just after**.

Because hooks are code, they run **every single time**. That makes them perfect for rules that **must** hold.

| Hook (common names) | When it runs | Typical use |
|---|---|---|
| **PreToolUse** | Before a tool runs | **Block** something: "no refunds over $500 without approval", "don't touch the production config" |
| **PostToolUse** | After a tool runs | **Clean up** the result: convert all dates to one format, cut 40 fields down to the 5 you need, run a code formatter |
| Others (e.g. **Stop**, **SessionStart**, **UserPromptSubmit**) | At session events | Checks before finishing, adding information at the start |

**Everyday example — the airport:** PreToolUse is the **security check** before boarding (you can be stopped). PostToolUse is **baggage claim** (your bags come out sorted and ready).

> 🔑 **Prompt vs hook:** "Please don't issue refunds over $500" in the prompt = a polite sign (usually obeyed). A PreToolUse hook that blocks refunds over $500 = a lock (always obeyed). For **must** rules, use the lock.

Hooks exist both in the **Agent SDK** (for agents you build) and in **Claude Code** (configured in its settings files).

> ✅ **Check yourself**
> 1. Why are hooks more reliable than prompt instructions?
> 2. Which hook would you use to stop a dangerous action? Which to tidy up tool output?

---

## 8. MCP — the universal plug

### The problem MCP solves

Every company system — Jira, GitHub, Slack, a database, Google Drive — needs its own connection code. Without a standard, every AI app would have to build its own connector for every system: a huge, messy amount of work.

### What MCP is

**MCP (Model Context Protocol)** is an **open standard** (introduced by Anthropic) for connecting AI apps to outside systems.

**Everyday example — USB-C:** before USB-C, every device had its own charger. With one standard plug, any charger works with any device. MCP is the "USB-C for AI": build a connector **once**, and any MCP-compatible app can use it.

### The main parts

| Part | What it is | Example |
|---|---|---|
| **MCP server** | A program that offers access to one system | A "GitHub MCP server" |
| **MCP client / host** | The AI app that connects to servers | Claude Code, Claude Desktop, your own agent |

An MCP server can offer three kinds of things:

| Offers | What it is | Who decides to use it | Example |
|---|---|---|---|
| **Tools** | Actions Claude can call | The model | `create_ticket`, `search_issues` |
| **Resources** | Read-only data | The app | A list of documents, a database layout |
| **Prompts** | Ready-made prompt templates | The user | A "summarize incident" template |

### A few practical details

- Servers can run **locally** on your computer (talking via `stdio`, i.e. plain input/output) or **remotely** over the internet (via HTTP).
- When an MCP tool **fails while running**, it returns a result marked **`isError: true`**, so Claude can see what went wrong and react.
- In Claude Code, the team's shared servers are listed in a file called **`.mcp.json`** inside the project. Personal servers go in your own user settings.
- **Never put passwords or tokens in shared files.** Use **environment variables** like `${GITHUB_TOKEN}` — the real value lives only on each person's machine.
- For popular systems (Jira, GitHub, Slack) there are usually **existing MCP servers** — use them instead of building your own.

> ✅ **Check yourself**
> 1. What problem does MCP solve?
> 2. Name the three things an MCP server can offer.
> 3. Why use `${GITHUB_TOKEN}` instead of the real token in `.mcp.json`?

---

## 9. RAG — giving Claude your own documents

### The problem

Claude doesn't know your company's documents, and you can't paste 10,000 pages into every prompt (too big, too expensive).

### What RAG is

**RAG (Retrieval-Augmented Generation)** means: **first find the few relevant pieces** of your documents, **then give only those** to Claude along with the question.

- **Retrieval** = searching for the relevant pieces.
- **Augmented** = adding them to the prompt.
- **Generation** = Claude writes the answer using them.

**Everyday example — the open-book exam:** you don't memorize the whole textbook. When a question comes, you look up the right pages and answer from them. RAG is Claude's open-book exam.

### How it works

```
PREPARE (once)                          ASK (every question)
──────────────                          ───────────────────
documents                               question
   │                                       │
split into chunks                       find the most similar chunks
   │                                       │
turn each chunk into an "embedding"     put those chunks + the question in the prompt
   │                                       │
store in a vector database              Claude answers using them (ideally citing them)
```

- **Chunk** — a small piece of a document (e.g. a few paragraphs).
- **Embedding** — a list of numbers that captures a chunk's *meaning*, so chunks about similar things have similar numbers.
- **Vector database** — a database that can quickly find the chunks whose meaning is closest to the question.

### What matters for this exam

> 📌 The **inner workings** of embeddings and vector databases are **out of scope** for CCA-F. What you need is the idea, and how retrieved text affects the **context window**:
> - Retrieved results **take up context**. In long conversations, keep only the results from the last few searches (a "sliding window") so they don't crowd out the conversation.
> - RAG is **not** a replacement for the conversation history or for a fixed "case facts" block.
> - Keep track of **which document each fact came from** (its source), so answers can cite them.

> ✅ **Check yourself**
> 1. What do the R, A and G in RAG stand for?
> 2. Why not just paste all your documents into the prompt?
> 3. Why do retrieved results need managing in a long conversation?

---

## 10. Structured output — getting clean data back

Often you don't want a chatty answer; you want **data** a program can use, like:

```json
{"invoice_number": "INV-001", "total": 250.00, "due_date": "2026-01-31"}
```

### JSON Schema

A **JSON Schema** is a description of what valid data must look like: which fields exist, what type each is, and which are required.

| Schema word | Meaning | Example |
|---|---|---|
| **type** | Text, number, true/false, list, object | `"total": {"type": "number"}` |
| **required** | Must be present | `"required": ["invoice_number", "total"]` |
| **optional** | May be left out | (any field not in `required`) |
| **nullable** | May be `null` ("no value") | `"due_date": {"type": ["string", "null"]}` |
| **enum** | Must be one of a fixed list | `"category": {"enum": ["software", "hardware", "other"]}` |

### The reliable way to get JSON from Claude

Define a **tool whose input schema is the data you want**, and tell Claude it **must** call that tool (the `tool_choice` setting). Claude's tool "input" is then your neatly structured data.

### Two key lessons

1. **Allow "no value".** If a field might be missing (no due date on the invoice), make it **nullable**. Otherwise Claude may feel forced to **invent** a value. For a list with nothing in it, use an empty list `[]`.
2. **Valid shape ≠ correct content.** A schema guarantees the data *looks* right (right fields, right types). It can't guarantee the numbers are *true* (e.g. line items that don't add up to the total). Check that with **code** — **validation** — and if it's wrong, ask Claude again with the **specific error** ("line items add up to 240, but total says 250").

**Pydantic** is a popular Python library for this kind of checking.

> ✅ **Check yourself**
> 1. What does "nullable" mean, and why does it reduce made-up values?
> 2. A schema says `total` must be a number. Can it catch a wrong total?
> 3. When validation fails, what should you send back to Claude?

---

## 11. Claude Code — the AI coding assistant

### What it is

**Claude Code** is Anthropic's coding assistant. It runs in your **terminal** (the text window where you type commands) or inside code editors like VS Code. It can read your project, search it, edit files, run tests and explain code. Under the hood, it's an **agent** with built-in tools.

### Its built-in tools

| Tool | What it does |
|---|---|
| **Read** | Read a file |
| **Write** | Create or overwrite a whole file |
| **Edit** | Change one part of a file |
| **Bash** | Run a command (e.g. run the tests) |
| **Glob** | Find files **by name pattern** (e.g. all files ending `.test.js`) |
| **Grep** | Search **inside** files for text |

Memory trick: **G**lob = **G**et file names · Grep = **G**rab text inside files.

### Folders and paths (you'll see these everywhere)

- A **path** is a file's address, like `src/app/main.py`.
- **`~`** means **your home folder**. So `~/.claude/` is **your personal** Claude Code settings folder.
- **`.claude/`** inside a project folder is the **team's shared** settings, because it's saved with the project.
- A **glob pattern** matches many files: `**/*.test.ts` = "every file ending in `.test.ts`, in any folder".

> 🔑 **Rule of thumb:** `~/.claude/…` = just me. `.claude/…` in the project = the whole team.

### The key Claude Code features

| Feature | What it is | Everyday comparison |
|---|---|---|
| **CLAUDE.md** | A notes file Claude reads automatically every session: coding conventions, how to run tests, etc. | The "house rules" sheet on the fridge |
| **Personal vs project CLAUDE.md** | `~/.claude/CLAUDE.md` = only you; `CLAUDE.md` in the project = everyone | Your own notebook vs the classroom rules |
| **Rules files** (`.claude/rules/`) | Instructions that load only for certain files (e.g. only for test files) | A sign that only appears in the kitchen |
| **Slash commands** | Saved prompts you run by typing `/name`, e.g. `/review` | A speed-dial button |
| **Skills** | Packaged procedures (instructions + optional scripts) Claude loads only when relevant | A recipe card pulled out when needed |
| **Subagents** | Specialist helpers with their own separate context | Calling in a specialist |
| **Plan mode** | Claude investigates and proposes a plan; nothing changes until you approve | Drawing blueprints before building |
| **Hooks** | Your code that runs automatically at set moments (see §7) | The automatic door lock |
| **Permissions** | Settings that allow or forbid certain actions (e.g. never read `.env` secret files) | "Staff only" doors |
| **Headless mode** (`claude -p "…"`) | Running Claude Code from a script, with no person to answer questions | A self-checkout machine |

> ✅ **Check yourself**
> 1. What's the difference between Glob and Grep?
> 2. Your teammate doesn't get your coding rule. Where did you probably put it?
> 3. When would you use plan mode instead of letting Claude edit straight away?

---

## 12. Software-team basics: git, pull requests, CI/CD

Several exam scenarios are about software teams. Here's the vocabulary:

| Term | Plain meaning |
|---|---|
| **Repository (repo)** | A project's folder of code, with its full history |
| **Git** | The tool that tracks every change to the code (**version control**) |
| **Commit** | A saved snapshot of changes, with a message |
| **"Committed to the repo"** | Saved into the shared project, so **everyone on the team gets it** |
| **Branch** | A separate line of work, so you can change things without disturbing the main code |
| **Pull request (PR)** | "Please review my changes and merge them into the main code" — teammates (or Claude) review it first |
| **Merge** | Combining the approved changes into the main code |
| **CI/CD** (Continuous Integration / Continuous Delivery) | Automatic pipelines that **build, test and review** code every time someone pushes a change (e.g. GitHub Actions) |
| **Pipeline / job** | One automated run in CI |
| **Pre-merge check** | An automated check that **must finish before a PR can be merged** — so someone is waiting on it |
| **Environment variable** | A setting (like a secret token) stored on the machine, not in the code |

> 💡 **Why this matters:** in CI there's **no human** watching. If Claude Code stops to ask a question, the pipeline just hangs. That's why CI uses **headless mode** (`claude -p`) and asks for output in a fixed, machine-readable format (JSON).

> ✅ **Check yourself**
> 1. What is a pull request?
> 2. Why can't Claude Code ask questions during a CI run?

---

## 13. Making AI systems reliable

Real systems fail sometimes. These ideas come up again and again:

| Idea | Plain meaning | Everyday example |
|---|---|---|
| **Deterministic vs probabilistic** | Code always does the same thing; the model usually does | A lock vs a "please don't enter" sign |
| **Retry** | Try again after a failure | Redialing a busy phone line |
| **Exponential backoff** | Wait longer between each retry (1s, 2s, 4s…) | Not hammering redial every second |
| **Transient error** | A temporary failure that may work on retry (timeout, server busy) | A busy signal |
| **Permanent error** | Retrying won't help (no permission, against policy, missing information) | Calling a number that doesn't exist |
| **Idempotent** | Safe to repeat — doing it twice has the same effect as once | Pressing a lift button twice doesn't call two lifts |
| **Validation** | Checking data with code before trusting it | Checking a form is filled in correctly |
| **Escalation** | Handing a case to a human | "Let me get my manager" |
| **Human in the loop / human review** | A person checks risky or uncertain results | A supervisor signs off large refunds |
| **Provenance** | Knowing which source each fact came from | Footnotes in a report |
| **Graceful failure** | When part of a job fails, report what worked and what didn't — don't hide it or give up entirely | "I got 3 of 4 interviews; the 4th didn't reply" |
| **"Empty" vs "failed"** | "No results found" is a real answer; "the search crashed" is an error. Never mix them up | "You have no orders" vs "our system is down" |
| **Confidence** | How sure the model is. Models are **not good at judging their own confidence**, so don't rely on "I'm 90% sure" | — |

> ✅ **Check yourself**
> 1. Which errors are worth retrying, and which aren't?
> 2. Why does it matter whether a payment tool is idempotent?
> 3. Why is "no results" different from "search failed"?

---

## 14. Cost and speed: batches and caching

| Feature | What it does | Good for | Not for |
|---|---|---|---|
| **Message Batches API** | Send lots of requests at once; results come back **within 24 hours** at about **half the price** | Overnight reports, processing thousands of documents | Anything someone is **waiting** for (live chat, pre-merge checks) |
| **Prompt caching** | Re-use a big, unchanging start of a prompt (long instructions, a big document) across many calls, so it's cheaper and faster | Chat apps that resend the same long instructions every turn | — (it's a speed/cost feature, not a different way of running jobs) |

**Everyday example — laundry:** the batch service is like drop-off laundry: half price, but ready "by tomorrow". Great for the weekly wash; useless if you need a clean shirt in 10 minutes.

> ✅ **Check yourself**
> 1. Would you use the Batch API for a chatbot? Why not?
> 2. What does prompt caching save?

---

## 15. How it all fits together

Here's a customer-support agent, using almost every idea in this file:

```
Customer: "I was charged twice for order A1234. Refund one please!"
   │
   ▼
App sends to Claude (stateless API: system prompt + full conversation + tool list)
   │
   ▼
AGENT LOOP
   ├─ Claude: tool_use → get_customer          (TOOL, via an MCP server)
   │     PreToolUse HOOK: is the customer verified?  ✔
   ├─ Claude: tool_use → lookup_order(A1234)   (TOOL)
   │     PostToolUse HOOK: converts all dates to one format
   ├─ Claude: tool_use → process_refund($40)
   │     PreToolUse HOOK: refund ≤ $500 limit?  ✔  (a lock, not a sign)
   │     Tool is IDEMPOTENT: a retry won't refund twice
   └─ Claude: end_turn → "Done! $40 is refunded; you'll see it in 3–5 days."
   │
   ▼
Case-facts block saved (customer ID, order, amount) for the rest of the conversation
If anything had needed a human → ESCALATION with a short structured summary
```

And the same building blocks appear everywhere else:
- **Research system** = a **coordinator** + **subagents** (search, analyze, write) + **provenance** for every fact.
- **Data extraction** = **tool use + JSON schema** + **validation** + **Batch API** for big volumes.
- **Claude Code for a team** = **CLAUDE.md** + **rules** + **commands/skills** + **hooks/permissions** + **headless mode** in **CI**.

---

## 16. Mini glossary (A–Z)

| Term | Meaning |
|---|---|
| **Agent** | Claude + tools + a loop, working through a task step by step |
| **Agent SDK** | Anthropic's toolkit for building agents (loop, tools, subagents, hooks, sessions) |
| **API** | A way for programs to ask other programs for things |
| **Batch API** | Many requests at once, results within 24h, ~half price |
| **Chunk** | A small piece of a long document |
| **CI/CD** | Automatic build/test/review pipelines run on every code change |
| **CLAUDE.md** | Instruction file Claude Code reads automatically |
| **Context window** | Everything the model can see in one request |
| **Coordinator / orchestrator** | The "manager" agent that splits work among subagents |
| **Deterministic** | Always behaves the same (code) |
| **Embedding** | Numbers representing a piece of text's meaning (used in RAG) |
| **Escalation** | Handing a case to a human |
| **Few-shot** | Putting a few worked examples in the prompt |
| **Glob / Grep** | Find files by name / search text inside files |
| **Hallucination** | The model inventing a fact, number or ID |
| **Hook** | Your code that runs automatically at a fixed moment (e.g. before a tool runs) |
| **Idempotent** | Safe to do twice |
| **JSON** | A simple text format for data |
| **JSON Schema** | A description of what valid JSON must look like |
| **LLM** | Large Language Model — an AI that reads and writes text |
| **max_tokens** | The cap on how long a reply can be |
| **MCP** | Model Context Protocol — the standard "plug" connecting AI apps to outside systems |
| **Nullable** | A field that may be `null` (no value) |
| **Plan mode** | Claude proposes a plan before changing anything |
| **Probabilistic** | Usually behaves the same, but not always (the model) |
| **Prompt** | The text sent to the model |
| **Provenance** | Where a fact came from |
| **PR (pull request)** | A proposed code change waiting for review |
| **RAG** | Retrieval-Augmented Generation — look up relevant documents, then answer from them |
| **Session** | One ongoing conversation with an agent; can be resumed or forked |
| **Skill** | A packaged procedure Claude Code loads when relevant |
| **Slash command** | A saved prompt run by typing `/name` |
| **Stateless** | Remembers nothing between requests |
| **stop_reason** | Why Claude stopped: `end_turn`, `tool_use`, `max_tokens` |
| **Subagent** | A "worker" agent with its own separate context |
| **System prompt** | Standing instructions from the app builder |
| **Token** | A small chunk of text (~¾ of a word) |
| **Tool** | A function in your program that Claude can ask to run |
| **tool_choice** | Setting that controls whether Claude may or must call a tool |
| **Validation** | Checking data with code before trusting it |
| **Vector database** | A database that finds text by meaning (used in RAG) |

---

## 17. Your learning path from here

1. ✅ **Finish this file** and answer every "Check yourself" box out loud or on paper.
2. 🧪 **Try it** (optional but powerful): chat with Claude; install Claude Code and ask it to explain a small project; look at a CLAUDE.md file.
3. 📘 **Read `CCAF_Quick_Guide.md`** — it turns these basics into the exam rules, with memory stories, traps and drills.
4. 🗓️ **Follow `CCAF_1_Day_Prep_Guide.md`** for a structured study day.
5. 📝 **Take the mocks** in the `mocks/` folder. Review every wrong answer and find the rule behind it in the Quick Guide.
6. 📚 **Official free courses** (Anthropic Academy): *Building with the Claude API*, *Introduction to Model Context Protocol*, *Claude Code in Action* — https://anthropic.skilljar.com/

> 🌱 **Remember the one big idea:** the model is smart but **probabilistic**. Good architecture means giving it **clear instructions and good tools**, and putting **code** around it for anything that **must** happen.
