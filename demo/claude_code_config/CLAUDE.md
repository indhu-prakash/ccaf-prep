# Project instructions for Claude Code

<!--
EXAM LINK (D3 3.1): CLAUDE.md = PREFERENCES and conventions (guidance).
  - Loaded automatically. Hierarchy: ~/.claude/CLAUDE.md (you only, not shared)
    -> ./CLAUDE.md or ./.claude/CLAUDE.md (project, committed, shared with the team)
    -> subfolder CLAUDE.md (loaded when Claude works in that folder).
  - CLAUDE.local.md = your personal project notes (gitignored).
  - Things that MUST NEVER happen  -> permission deny rule in .claude/settings.json
  - Things that MUST run every time -> hook in .claude/settings.json
  - /memory shows which memory files are loaded. Use @path to import another file.
-->

## Stack
- TypeScript + Node 22, pnpm (never npm), Vitest for tests.

## Conventions (preferences)
- Prefer named exports over default exports.
- Use the shared logger in `src/lib/logger.ts`, not `console.log`.
- Keep functions under ~40 lines; extract helpers instead of nesting.

## Commands
- Test: `pnpm test`   Lint: `pnpm lint`   Build: `pnpm build`

## Imports
@docs/architecture.md
