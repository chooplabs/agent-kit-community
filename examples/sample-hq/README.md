# Sample HQ (`Garden` — fictional worked example)

This example shows how three tiny independent repositories work together using Agent Kit's modules — without combining them into a monorepo:

- **[hq/](hq/AGENTS.md)** — Shared operating rules, approval gates and a plain [projects.md](hq/projects.md) map.
- **[garden-site/](garden-site/AGENTS.md)** — Public website repo (deploy-on-merge, visual checks, owns site styling).
- **[garden-editorial/](garden-editorial/AGENTS.md)** — Newsletter and story pipeline repo (drafts only, never auto-sends to subscribers).

Use this folder as a structural reference. When adapting to your own repos, replace `Garden` and the relative paths with your real repositories, checkout paths and test commands.
