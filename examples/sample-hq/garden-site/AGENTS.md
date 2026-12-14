# Garden Site

Public website for Garden. Follow the shared rules in [Garden HQ](../hq/AGENTS.md) plus the repo-specific rules below.

## Ownership

| Component | Source to edit | Used by | Proof |
| --- | --- | --- | --- |
| Website pages & styling | `src/` | Public readers | `npm test` + visual screenshot check |
| Published story data | Owned by [Garden Editorial](../garden-editorial/AGENTS.md) | Rendered by `src/pages/` | Verify feed schema before changing |

## Repo-specific rules

- **Merging to `main` deploys production.** Reversible site fixes merge after checks and independent review pass (unless they hit another approval gate); verify the deploy run and live page after merge.
- Visible UI or layout changes require before/after verification before merging.
- Release notes and published dates use ISO format (`YYYY-MM-DD`).
- Keep credentials and analytics keys out of Git.
