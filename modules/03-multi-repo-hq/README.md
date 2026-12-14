# 03. Multi-repo HQ

Coordinate several related repositories from one lightweight hub without merging them into a monorepo or moving existing folders.

See [examples/sample-hq](../../examples/sample-hq/README.md) for a complete, tiny fictional layout (`Garden`).

## How the hub-and-spoke layout works

1. **One small private `hq` repository** holds:
   - `AGENTS.md` (+ `CLAUDE.md` pointing to `@AGENTS.md`): shared operating rules, approval gates and review standards.
   - `projects.md` (or `registry/projects.toml`): a map of every active repo — its purpose, local checkout path, test command, deployment effect and owner.
   - `skills/`: cross-project skills that apply across multiple repos.
   - `routines/`: manual hygiene checklists (keep schedules in your actual scheduler, not hidden in docs).
2. **Every product repo stays independent:**
   - Keeps its own Git history, CI, branches and deployment rules.
   - Has a short root `AGENTS.md` (+ `CLAUDE.md`) that points to `hq/AGENTS.md` and adds **only** repo-specific rules (build/test commands, deploy-on-merge warnings, local restrictions).
   - Stores decisions and lessons about that product inside the repo that owns the code — never duplicated in `hq`.

## Adopting an existing multi-repo setup in place

1. **Do not move or rename existing repositories.** Record their current checkout paths in `hq/projects.md`.
2. **One primary checkout per multi-repo product:** If one product spans two repos (for example `garden-site` and `garden-editorial`), pick one primary map that lists both repos, which repo prepares data, which displays it, and how to test each independently.
3. **Multi-folder workspaces:** Where your editor or agent client supports multi-folder workspaces, add the active checkouts for one product together while keeping each repo's Git history separate. If a client opens only one folder at a time, record the sibling paths in `projects.md` and pass them explicitly in handoffs.
4. **Moving a component later:** Follow the `Moving a component` checklist in [skills/project-handoff/SKILL.md](../../skills/project-handoff/SKILL.md) before retiring an old path.

## Verify the setup

Ask a fresh agent (with no prior chat) which repo owns a given workflow, how to test it, and what happens when a PR merges. Expect exact file citations from both `hq` and the owning repo.
