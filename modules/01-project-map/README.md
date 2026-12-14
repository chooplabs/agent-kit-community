# 01. Project map (`AGENTS.md` + client bridges)

Give every coding agent (Claude Code, Codex, Gemini CLI, Cursor) one short entry point that explains what the repo does, how to test it, who owns each piece and which rules apply.

## What to copy

- Starter map: [AGENTS.md](AGENTS.md)
- Root bridge for Claude Code: [CLAUDE.md](CLAUDE.md) (one line: `@AGENTS.md`)
- Optional root bridge for Gemini CLI: a `GEMINI.md` file containing `@AGENTS.md` (Gemini CLI defaults to reading `GEMINI.md`, not `AGENTS.md`, unless configured otherwise)

## Adopting in a brand-new repo

1. Copy [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) to the repo root. If you use Gemini CLI with its default settings, also add a root `GEMINI.md` containing `@AGENTS.md` (or configure Gemini CLI to read `AGENTS.md`).
2. Fill in the real project purpose, test command, ownership rows and any local restrictions. Remove rows you do not use.
3. Verify with Check 1 in [verify/checks.md](../../verify/checks.md) in each client you use.

## Adopting in an existing repo

Never overwrite an existing `AGENTS.md`, `CLAUDE.md`, `.claude/CLAUDE.md` or `GEMINI.md` without explicit owner approval.

### Preventing client shadowing and missed rules

When a repository already has client-specific instructions, adding `AGENTS.md` introduces two failure modes: a client may keep reading only its own file and ignore `AGENTS.md`, while other clients may read only `AGENTS.md` and miss pre-existing rules. Pick one clean bridge with the owner:

- **Option A (unify with owner approval):** Move the existing shared rules into `AGENTS.md` verbatim, add any approved new sections, and replace the client file with a one-line import:
  - Root `CLAUDE.md` → `@AGENTS.md`
  - Nested `.claude/CLAUDE.md` → `@../AGENTS.md`
  - Root `GEMINI.md` (if using Gemini CLI defaults) → `@AGENTS.md`
- **Option B (minimal diff, keep pre-existing rules in place):** Leave all pre-existing rules untouched in the existing file, add only the approved new modules (such as approval gates or skill pointers) into `AGENTS.md`, and connect both directions:
  - For root `CLAUDE.md`: prepend `@AGENTS.md` at the top of `CLAUDE.md`, **and** add `Also read CLAUDE.md for existing local rules.` near the top of `AGENTS.md`.
  - For nested `.claude/CLAUDE.md`: prepend `@../AGENTS.md` at the top of `.claude/CLAUDE.md`, **and** add `Also read .claude/CLAUDE.md for existing local rules.` near the top of `AGENTS.md`.
  - For root `GEMINI.md`: prepend `@AGENTS.md` at the top of `GEMINI.md` (or configure Gemini CLI's context filename), **and** add `Also read GEMINI.md for existing local rules.` near the top of `AGENTS.md`.

Always run Check 2 in [verify/checks.md](../../verify/checks.md) in each client you use (including Codex and Gemini CLI) to confirm neither pre-existing nor newly adopted rules are missed.

### Keeping skills discoverable across tools

- Store repo-local skills under `.agents/skills/<name>/SKILL.md` (recognized by Codex, Gemini CLI and standard skill managers).
- For Claude Code:
  - If `.claude/skills` does not exist yet, link `.claude/skills` to `../.agents/skills`.
  - If `.claude/skills/` already exists with local skills, leave existing entries untouched and link **each newly copied skill directory** individually (for example, `.claude/skills/project-handoff` → `../../.agents/skills/project-handoff`) only when that skill name does not already exist.
  - If `.claude/skills` is already a symlink, inspect its target manually rather than replacing it.
- For Gemini, note the owning checkout path if skills live outside the current repository.
