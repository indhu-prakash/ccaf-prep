---
paths:
  - "**/*.test.ts"
  - "**/*.spec.ts"
---

<!--
EXAM LINK (D3 3.3): path-scoped rules. This file loads ONLY when Claude works on files that
match `paths` (test files anywhere in the repo), so it doesn't waste context elsewhere.
Use this when files share a pattern but are spread across many folders.
No common pattern? Put the rule in each folder's own CLAUDE.md instead.
-->

# Testing conventions
- Use Vitest `describe`/`it`; one behaviour per `it`.
- Use the factories in `test/factories/`; never hand-build large fixtures.
- Mock network calls with `msw`, never hit real services.
