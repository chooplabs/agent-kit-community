# Agent Kit

A lightweight, provider-independent catalog of operating rules, multi-repo HQ patterns and reusable skills for AI coding agents (Claude Code, Codex, Gemini CLI, Cursor and similar tools).

**No installer. No framework lock-in. To adopt it, don't fork — clone it beside your project and copy only what fits.**

[MIT license](LICENSE) · [Adopt guide for agents](ADOPT_FOR_AGENTS.md) · [Worked example](examples/sample-hq/README.md) · [Verification checks](verify/checks.md) · [Contribute](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Releases](https://github.com/chooplabs/agent-kit-community/releases)

## Get the kit and paste into your coding agent

Clone Agent Kit beside your project (or download the versioned ZIP from Releases, compare it against `SHA256SUMS` when included, and extract it to `../agent-kit`):

```sh
git clone https://github.com/chooplabs/agent-kit-community.git ../agent-kit
```

Then open your project folder (or your workspace containing several projects) in Claude Code, Codex, Gemini CLI or Cursor and paste this prompt:

> Read `../agent-kit/ADOPT_FOR_AGENTS.md` and `../agent-kit/README.md`. First run a read-only inventory of my current setup (existing `AGENTS.md`, `CLAUDE.md`, `.claude/CLAUDE.md`, `GEMINI.md`, `.cursorrules`, skills, symlinks, memory or MCP tools, and Git status). Recommend only the pieces that solve real gaps (typically 1–3 modules or skills for an existing setup, or the small starter bundle for a new repo) without breaking or reorganizing what I already have. Wait for my approval, then copy and adapt only the approved pieces on a new Git branch, commit them there and run the verification checks in `../agent-kit/verify/checks.md` with a fresh session. Leave search, publication, paid calls, global configs and schedules untouched unless I ask.

## What you can copy

Each piece works on its own. Adopt one module in an existing repo, or combine all five into a personal HQ across multiple repositories. Everything assumes **one lead thread per task** (bringing in temporary subagents only when isolation or independent review helps — no permanent agent personas) and Git-first rules.

| Piece | What it solves | Copy from |
| --- | --- | --- |
| **01. Project map** | One short `AGENTS.md` + `CLAUDE.md` bridge so every agent reads the same rules without shadowing | [modules/01-project-map](modules/01-project-map/README.md) |
| **02. Approval gates** | Clear line between reversible work agents do freely and actions that stop for your approval | [modules/02-approval-gates](modules/02-approval-gates/README.md) |
| **03. Multi-repo HQ** | One lightweight hub tracking multiple independent repos, owners and test commands | [modules/03-multi-repo-hq](modules/03-multi-repo-hq/README.md) |
| **04. Review lanes** | Light vs. full change lanes and cross-company independent review rules | [modules/04-review-lanes](modules/04-review-lanes/README.md) |
| **05. Memory & search** | Git-first decisions and lessons, optional local search, guidance health checks and GBrain pairing | [modules/05-memory-and-search](modules/05-memory-and-search/README.md) |
| **Handoff skill** | Transfer unfinished work, multi-repo changes and review state cleanly between agents | [skills/project-handoff](skills/project-handoff/SKILL.md) |
| **Memory skill** | Route corrections to the right test, skill or doc and flag superseded rules | [skills/project-memory](skills/project-memory/SKILL.md) |
| **Lesson review routine** | Manual checklist for pruning stale or conflicting guidance | [routines/review-lessons.md](routines/review-lessons.md) |
| **Guidance doctor** | Copyable stdlib-only check for broken links, shadowed `CLAUDE.md`/`GEMINI.md` and duplicate skills | [scripts/doctor.py](scripts/doctor.py) |
| **Sample HQ** | Tiny fictional 3-repo HQ (`hq` + `garden-site` + `garden-editorial`) showing how the pieces connect | [examples/sample-hq](examples/sample-hq/README.md) |
| **Verification checks** | Fresh-session prompts proving old and new rules work without leaks | [verify/checks.md](verify/checks.md) |

## Works well with (optional)

Agent Kit owns only the thin **operating-system layer** (project maps, approvals, handoffs, review rules and lesson hygiene). It deliberately does not bundle coding workflows or a memory server:

- **Coding workflows:** Install upstream plugins such as Compound Engineering or Superpowers through your agent's plugin manager, then reference their review/planning steps from [04. Review lanes](modules/04-review-lanes/README.md).
- **Shared MCP memory:** Start with plain Git + `rg` or the built-in [optional local search](search/README.md). If you want cross-client MCP memory and a wikilink knowledge graph, pair Agent Kit with [GBrain](https://github.com/garrytan/gbrain) as described in [05. Memory & search](modules/05-memory-and-search/README.md).
- **Skills only:** You can copy `skills/project-handoff` and `skills/project-memory` directly into `.agents/skills/` (or install them with any standard `.agents/skills/` skill manager) without adopting the rest of the kit.

## Checking for updates

Because you copy and adapt files into your own repositories, nothing updates behind your back. When a new version lands, read [CHANGELOG.md](CHANGELOG.md) (or ask your agent to compare it against your setup) and cherry-pick only the changes you want.

## Testing this repository

Requires Python 3.11 or newer and Git. No third-party packages are needed for the core test suite.

```sh
python3 -B -m unittest discover -v
git diff --check
```

## License

Agent Kit is available under the [MIT license](LICENSE). Keep the copyright and permission notice with copies or substantial portions of the kit. Adopting patterns leaves your own project license untouched. When redistributing copied templates or skills, include the kit's license alongside them, for example in `third_party/agent-kit/LICENSE`.
