---
description: Fix a GitHub issue by number
argument-hint: "[issue number]"
---

<!--
EXAM LINK (D3 3.2): custom slash command -> run it as /fix-issue 123.
Project commands: .claude/commands/ (shared with the team via git).
Personal commands: ~/.claude/commands/ (only you, every project).
$ARGUMENTS is replaced by what the user types after the command.
-->

Fix GitHub issue #$ARGUMENTS.

1. Read the issue with `gh issue view $ARGUMENTS`.
2. Find the relevant code (Grep for entry points, then Read to follow the imports).
3. Write a failing test first, then make it pass.
4. Run `pnpm test` and `pnpm lint`.
5. Summarise the change and the root cause in 3-5 lines.
