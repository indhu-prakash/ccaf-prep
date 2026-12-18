# Code review instructions

<!--
EXAM LINK (D3 3.6, new in guide v1.2): REVIEW.md holds repository instructions that apply
ONLY to code review - what review should flag and what it should skip.
It does not change how Claude behaves in other tasks (that is CLAUDE.md's job).
-->

## Always flag
- New HTTP endpoints without a rate-limit check.
- SQL built with string concatenation (must be parameterised).
- Secrets, tokens or keys in code or config.

## Skip
- Formatting and import order (the linter enforces these).
- Anything under `gen/` or `vendor/` (generated or third-party code).

## Output
- One comment per real problem, with file:line, why it matters, and a suggested fix.
- Don't repeat findings already posted on earlier commits of the same PR.
