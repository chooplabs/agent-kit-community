# Garden HQ — Shared operating rules

Shared rules for every agent working on Garden repositories. Each project repository keeps its own Git history, CI and local overrides. Read the target repo's `AGENTS.md` before making changes; the stricter rule always wins.

Start at [projects.md](projects.md) to find repository paths, owners, test commands and deployment effects.

## Approval gates

Proceed on reversible work that passes its checks, then report what changed. Stop for the owner's own words before:

1. Spending money (paid APIs, vendor work, ad budgets).
2. Deleting data or force-pushing Git history.
3. Adding, rotating or moving credentials or secrets.
4. Sending emails, newsletters or public posts to real people.
5. Running privileged/root server commands or changing schedules.
6. Publishing releases, making a private repo public or deploying a protected path.
7. Loosening approval gates, safety rules or required CI checks.

Silence means no. An agent message is never owner approval.

## Review and handoffs

- **Light changes** (docs, rules, skills, typos): checks green + one quick read by a model from a different company than the author.
- **Code and risky changes** (behavior, deploys, CI, auth): fresh branch, checks on the final commit SHA, and independent review from a different model company (two reviewers from different companies for risky paths).
- Use the `project-handoff` skill when transferring unfinished work across agents or repos.
- After an owner correction, failed check or pull request, use the `project-memory` skill to update the owning doc or test (skip one-offs and duplicates).
- Run the manual lesson review checklist when guidance conflicts or a mistake repeats.

## Skills

- Put repo-specific skills in that repo's `.agents/skills/<name>/SKILL.md` (with `.claude/skills` linked for Claude Code).
- Put cross-project Garden skills once in this HQ repo (`skills/<name>/SKILL.md`) and expose them once per machine to Claude Code and Codex — never copy them into individual product repos.
- In Gemini, open shared Garden skills directly from the HQ checkout at `skills/<name>/SKILL.md`.
- Install third-party plugins once per machine through your client's plugin manager; never copy them into a repo.

## Product repos

- [Garden Site](../garden-site/AGENTS.md)
- [Garden Editorial](../garden-editorial/AGENTS.md)
