# CCA-F Prep Kit: Claude Certified Architect – Foundations

A free, community study kit for the **Claude Certified Architect – Foundations (CCA-F)** exam, created by **[Indhu Prakash K V (IP)](https://www.linkedin.com/in/indhu-prakash-k-v/)** ([LinkedIn](https://www.linkedin.com/in/indhu-prakash-k-v/) · [GitHub](https://github.com/indhu-prakash)).
It has a beginner prerequisites guide, study guides, six timed 60-question mock exams (two foundation, four exam-standard) that run in your browser, and a small runnable demo agent.

> **Unofficial.** This project is not affiliated with or endorsed by Anthropic.
> It contains **no real exam questions and no exam dumps**. Every mock question is original and written to test the principles in the public exam guide.

**Take the mocks online:** https://indhu-prakash.github.io/ccaf-prep/

---

## Study flow

Follow the files in this order:

```
 1. Prerequisites  ──►  2. Quick Guide  ──►  3. 1-Day Prep Guide  ──►  4. Mock exams  ──►  5. Book the exam
  (the basics)          (learn it all)        (revise & drill)          (test yourself)     (80%+ on every mock)
```

| Step | File | What you do | Time |
|---|---|---|---|
| **1. Prerequisites** | [CCAF_Prerequisites.md](CCAF_Prerequisites.md) | Learn the basics: LLMs, tokens, APIs and JSON, tools, agents, hooks, MCP, RAG, Claude Code, git and CI/CD. Answer every "Check yourself" box. *Already comfortable with these? Skim it and move on.* | ~2 hours |
| **2. Quick Guide** | [CCAF_Quick_Guide.md](CCAF_Quick_Guide.md) | Learn all 5 exam domains in depth: the rules, memory stories, traps, tie-breakers and drills | 1–2 days |
| **3. 1-Day Prep Guide** | [CCAF_1_Day_Prep_Guide.md](CCAF_1_Day_Prep_Guide.md) | Follow the one-day plan: must-know lists, scenario cards, trap table and night-before review | 1 day |
| **4. Mock exams** | [mocks/](mocks/) | Mocks 1–2 (foundation) → Mocks 3–5 (exam standard) → Final Mock last. After each one, find the rule behind every wrong answer in the Quick Guide | 2 hours each |
| **5. Book the exam** | [CCA-F exam page](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification) | Book when you score **above 80% on every mock** | |

> 💡 Keep the **Quick Guide** open while you do steps 3 and 4. It's the reference for every rule the prep guide and mocks test.

---

## What's inside

| File / folder | What it is | Use it for |
|---|---|---|
| [CCAF_Prerequisites.md](CCAF_Prerequisites.md) | Beginner basics in plain English: LLMs, tokens, APIs and JSON, tools, agents, hooks, MCP, RAG, structured output, Claude Code, git and CI/CD, with self-check questions | Step 1: start here if you're new to AI, agents or APIs |
| [CCAF_Quick_Guide.md](CCAF_Quick_Guide.md) | Full reference: all 5 domains, CLI tables, MCP, tie-breakers, flash items | Step 2: learning every topic, and look-ups later |
| [CCAF_1_Day_Prep_Guide.md](CCAF_1_Day_Prep_Guide.md) | A one-day plan: must-know ideas per domain, scenario cards, traps, night-before list | Step 3: focused revision before the mocks and the exam |
| [mocks/](mocks/) | 6 mock exams, single HTML files, no install | Self-testing |
| [demo/](demo/) | A runnable support agent showing loops, hooks, tool errors, case facts, plus sample Claude Code config | Seeing the concepts as code |

### The mock exams

| Mock | Level | Modes | When to take it |
|---|---|---|---|
| [Mock 1](mocks/CCAF_Mock_Test_1.html) | Foundation | Practice + Exam | Start here. Checks that you understand the core ideas |
| [Mock 2](mocks/CCAF_Mock_Test_2.html) | Foundation | Practice + Exam | After reviewing your Mock 1 mistakes |
| [Mock 3](mocks/CCAF_Mock_Test_3.html) | Exam standard | Practice + Exam | After 80%+ on Mocks 1 and 2 |
| [Mock 4](mocks/CCAF_Mock_Test_4.html) | Exam standard | Practice + Exam | After Mock 3. Drills agent loops, tool tracing, CI structured output, sampling and provenance |
| [Mock 5](mocks/CCAF_Mock_Test_5.html) | Exam standard | Practice + Exam | After Mock 4. Drills sessions and forking, MCP resources, skills, CI limits, batch SLAs and crash recovery |
| [Final Mock](mocks/CCAF_Final_Mock.html) | Exam standard | Exam only | Last, once, under exam conditions |

Each mock has 60 questions with one correct answer out of four: 10 per exam scenario, weighted like the exam domains (D1 16 · D2 11 · D3 12 · D4 12 · D5 9). Scores are saved in your browser only (`localStorage`). Nothing is sent anywhere.

> ✅ **When are you ready?** Once you score **above 80% on every mock** (Mocks 1–5 and the Final Mock), you're in good shape to book the exam. 80% is a safety margin over the real pass mark (720/1000, scaled), not an official conversion.

---

## Official Anthropic resources

Always treat these as the source of truth. If this kit disagrees with them, they win (and please open an issue).

| Resource | Link |
|---|---|
| **CCA-F exam page**: the official **Exam Guide (PDF)**, Certification Terms and Exam Policy | [anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification) |
| Claude certifications overview | [claude.com/resources/articles/four-role-based-claude-certifications](https://claude.com/resources/articles/four-role-based-claude-certifications) |
| Certifications FAQ (proctoring, badge) | [academy.claude.com/help/faq](https://academy.claude.com/help/faq) |
| Claude Partner Network (exam access is through the partner network) | [anthropic.com/news/claude-partner-network](https://www.anthropic.com/news/claude-partner-network) |
| Partner Network learning path | [anthropic.skilljar.com/page/claude-partner-network-learning-path](https://anthropic.skilljar.com/page/claude-partner-network-learning-path) |
| Free course: Building with the Claude API | [anthropic.skilljar.com/claude-with-the-anthropic-api](https://anthropic.skilljar.com/claude-with-the-anthropic-api) |
| Claude API docs | [platform.claude.com/docs](https://platform.claude.com/docs/en/home) |
| Claude Code docs | [code.claude.com/docs](https://code.claude.com/docs) |
| Model Context Protocol spec | [modelcontextprotocol.io/specification](https://modelcontextprotocol.io/specification) |

## How to study

1. **New to AI, agents or APIs?** Read [CCAF_Prerequisites.md](CCAF_Prerequisites.md) first and answer its self-check questions.
2. Download the **official Exam Guide (PDF)** from the [CCA-F exam page](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification) and read the domain list.
3. Read [CCAF_Quick_Guide.md](CCAF_Quick_Guide.md) top to bottom to learn every domain.
4. Follow [CCAF_1_Day_Prep_Guide.md](CCAF_1_Day_Prep_Guide.md) for focused revision, keeping the Quick Guide open for detail.
5. Take **Mock 1** and **Mock 2** (foundation). Note the principle behind every miss and re-read that guide section.
6. Take **Mocks 3, 4 and 5** (exam standard) in exam mode. Review every wrong answer's explanation.
7. Take the **Final Mock** once, in exam mode, with no notes.
8. **Above 80% on all mocks? Book the exam.** If not, re-study your weakest domain and retake that mock with "Only questions I got wrong".
9. Optional: run the demo (`cd demo && python run_demo.py`, no API key needed).

## Run locally

Clone the repo and double-click any file in `mocks/`. It opens in your browser and works offline.

```bash
git clone https://github.com/indhu-prakash/ccaf-prep.git
```

## Publish the mocks with GitHub Pages

Repo **Settings → Pages → Source: Deploy from a branch → `main` / root**. The landing page is [index.html](index.html).

---

## Contributing

Found a wrong answer key, an outdated fact or a typo? Please open an issue or a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).
Claude features change fast, so corrections with a link to the official docs are very welcome.

## License

- Code (HTML/JS in `mocks/`, `index.html`, `demo/`): [MIT](LICENSE)
- Study content (guides, notes, questions, explanations): [CC BY 4.0](LICENSE-CONTENT.md)

"Claude" and "Anthropic" are trademarks of Anthropic, PBC. They are used here only to describe what the material covers.
