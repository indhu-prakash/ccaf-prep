# Contributing

Thanks for helping other people pass CCA-F. Small fixes are as valuable as big ones.

## Ground rules

1. **No real exam questions, no dumps.** Don't paste, paraphrase or "reconstruct" questions from the live exam or from paid or leaked dumps. Pull requests that do this will be closed. Write original questions that test a principle.
2. **Cite a source for facts.** When you correct a fact (a CLI flag, an API field, MCP behaviour), link the official Anthropic docs or spec in the PR.
3. **Add, don't remove.** In the guides, prefer adding or correcting text over deleting sections, so topics that are already covered stay covered.

## Reporting a wrong answer

Open an issue with the **Question error** template. Include the mock number, the question number, the answer you think is correct and why (with a doc link if you have one).

## Adding or editing mock questions

Each mock is one HTML file. The questions live in a `const QUESTIONS = [...]` JSON array:

```json
{
  "s": "Customer Support Resolution Agent",
  "d": "D1",
  "q": "Question text",
  "o": ["Option A", "Option B", "Option C", "Option D"],
  "a": [1],
  "e": "Why B is right and why the others are wrong"
}
```

- `s`: one of the six exam scenarios, spelled exactly: *Customer Support Resolution Agent*, *Code Generation with Claude Code*, *Multi-Agent Research System*, *Developer Productivity with Claude*, *Claude Code for Continuous Integration*, *Structured Data Extraction*
- `d`: domain `D1` to `D5`
- `t` (optional, used from Mock 4 on): the official task statement the question tests, e.g. `"1.1"`
- `a`: zero-based index of the one correct option, as a one-item array (e.g. `[1]`)
- Keep mocks at 60 questions, 10 per scenario, with domain counts D1 16 / D2 11 / D3 12 / D4 12 / D5 9.
- **Avoid length bias:** the correct option shouldn't usually be the longest (or the shortest) one.
- Open the file in a browser after editing and check that it loads (a JSON typo breaks the whole mock).

## Pull requests

- Keep each PR to one topic.
- Fill in the PR template checklist.
- Be kind in reviews. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
