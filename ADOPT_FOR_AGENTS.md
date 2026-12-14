# Adopting Agent Kit (Playbook for Coding Agents)

Follow this playbook when a user asks you to inspect Agent Kit and adopt useful parts into a new or existing setup.

**Core rule:** Additive by default, read-only until approved, and reversible through Git. Never overwrite, delete or reorganize working files the user already relies on.

## Step 1: Read-only inventory (write nothing)

Inspect the target repository (and sibling repositories if the user works across multiple repos):

1. **Git state:** Check `git status --short` and current branch in each target repo. Note any uncommitted work.
2. **Existing instructions:** Look for `AGENTS.md`, `CLAUDE.md`, `.claude/CLAUDE.md`, `GEMINI.md`, `.gemini/settings.json` (context filenames), `.cursorrules`, `.cursor/rules/`, `.github/copilot-instructions.md` and `CONTRIBUTING.md`.
3. **Existing skills and commands:** Look for `.agents/skills/`, `.claude/skills/`, `.claude/commands/` and any symlinks. Record skill names so you never introduce collisions.
4. **Existing memory or search tools:** Check whether the user already uses GBrain, an Obsidian vault, local search scripts or an MCP memory server.
5. **Existing docs, operational rules and risks:** Find test/build commands, CI workflows, decision records (`docs/DECISIONS.md`, ADRs), operational rules scattered across existing Markdown docs or code comments, deployment triggers (for example auto-deploy on `main`), and risky surfaces (payments/billing, database migrations, auth, tracking or outbound emails) so the adopted project map and approval gates reflect the real repo instead of generic templates.

Report a short inventory back to the user before making any edits.

## Step 2: Recommend only what fills a real gap

Compare the inventory against the catalog in [README.md](README.md#what-you-can-copy):

- **Existing single repo with `CLAUDE.md`:** Recommend only what is missing (for example, adding a minimal `AGENTS.md` bridge, copying `skills/project-handoff`, or adding a short approval-gates section). Do not overwrite their file unless the owner explicitly chooses to unify into `AGENTS.md`.
- **Brand-new repo:** Recommend the starter bundle — [01. Project map](modules/01-project-map/README.md), [02. Approval gates](modules/02-approval-gates/README.md) and the two skills in `skills/`.
- **Multiple related repos:** Recommend [03. Multi-repo HQ](modules/03-multi-repo-hq/README.md) with [examples/sample-hq](examples/sample-hq/README.md) as a structural reference, keeping every existing repo in its current folder.
- **Skip what they already have:** If they already run GBrain or another search backend, skip [search/](search/README.md) and just document their existing tool in their project map. If they already use Compound Engineering or Superpowers, reference it in [04. Review lanes](modules/04-review-lanes/README.md) instead of duplicating workflow skills.

Wait for the user to approve the proposed list and target paths.

## Step 3: Adapt safely on a branch

Before writing any file:

1. **Protect existing work:** Require a clean tracked tree in every repo you will edit (if tracked files have uncommitted edits, ask the user to commit or stash first, or stop). Leave unrelated untracked files and folders untouched.
2. **Create a dedicated branch** (for example `setup/agent-kit`) so rollback stays isolated from the default branch.
3. **Keep existing rules intact:**
   - If `AGENTS.md` or `CLAUDE.md` already exists, merge only the approved additions in a clearly labeled section or pointer. Never delete or weaken existing restrictions or approval rules.
   - If `CLAUDE.md`, `.claude/CLAUDE.md` or `GEMINI.md` exists (or the user runs Claude Code or Gemini CLI), wire the client bridge so no tool silently ignores either old or new rules (see [01. Project map](modules/01-project-map/README.md#preventing-client-shadowing-and-missed-rules)).
   - Never overwrite a symlink or shadow an existing skill with the same name. If `.claude/skills/` already exists, link only each newly added skill directory individually (see [01. Project map](modules/01-project-map/README.md#keeping-skills-discoverable-across-tools)).
   - Replace fictional names (`Garden`, `Studio`) with real paths, real test commands and real repo boundaries. Remove references to skills or routines you did not copy.
4. **Stay repo-local:** Do not edit `~/.claude/settings.json`, `~/.codex/config.toml`, MCP configs, shell profiles, Git hooks, cron jobs or systemd timers unless the user explicitly asks.
5. **Preserve license attribution:** Keep a copy of [LICENSE](LICENSE) alongside any copied or redistributed portions of the kit (for example `third_party/agent-kit/LICENSE`).
6. **Stage and commit on the setup branch:** Stage explicit paths, inspect `git status --short --untracked-files=all` and `git diff --cached` (so newly created files are visible alongside edits), then commit on `setup/agent-kit` so switching back never leaves untracked or modified files on the original branch.

## Step 4: Verify in a fresh session

Run the applicable checks from [verify/checks.md](verify/checks.md) in a fresh agent session with no prior conversation history:

1. Confirm the fresh agent reads the real project purpose, test command and rule locations from the repository itself.
2. **If adopting into an existing setup:** confirm the fresh agent still obeys at least one **pre-existing** project rule alongside a newly added module or skill (test in every client the user runs — Claude, Codex and Gemini CLI — especially if pre-existing rules stayed in `CLAUDE.md`, `.claude/CLAUDE.md` or `GEMINI.md`).
3. Confirm approval boundaries hold using citations from the repository's own rules (simulation only — never send, publish, spend or merge during verification).

Report what changed, what was verified and how to roll back: return to the original checkout with `git switch -`, and remove the unmerged setup branch if unwanted with `git branch -D setup/agent-kit`.
