---
name: release-notes
description: Write release notes from merged PRs since the last tag. Use when the user asks for release notes or a changelog entry.
argument-hint: "[version, e.g. 2.4.0]"
allowed-tools: Bash(git log:*), Bash(git tag:*), Read, Write
context: fork
---

<!--
EXAM LINK (D3 3.2): skills = reusable, on-demand procedures.
- Project skills: .claude/skills/<name>/SKILL.md (shared via git). Personal: ~/.claude/skills/.
- `description` tells Claude WHEN to use it; only that is loaded until the skill runs.
- `allowed-tools` limits what the skill may use.
- `context: fork` runs it in a separate sub-context, so its verbose output doesn't fill
  the main conversation.
- `argument-hint` reminds users which argument to pass; $ARGUMENTS receives it.
Skill vs CLAUDE.md: CLAUDE.md = always-on conventions; skill = procedure used now and then.
-->

# Release notes for version $ARGUMENTS

1. Find the previous tag: `git tag --sort=-creatordate | head -1`.
2. List merged PRs since that tag: `git log <tag>..HEAD --merges --oneline`.
3. Group them under **Features**, **Fixes**, **Breaking changes**.
4. Write them to `CHANGELOG.md` under a new `## $ARGUMENTS` heading.
5. If no version was given, ask for it before doing anything.
