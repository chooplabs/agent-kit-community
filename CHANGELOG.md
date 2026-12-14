# Changes

## 0.4.2

Clarifies 3-tier skill placement across projects and multi-repo HQs, and incorporates feedback from early real-world adoptions.

- **Updated [03. Multi-repo HQ](modules/03-multi-repo-hq/README.md) and [examples/sample-hq/hq/AGENTS.md](examples/sample-hq/hq/AGENTS.md):** Added the 3-tier skill placement guide (project-local `.agents/skills/`, HQ-owned cross-project `<hq>/skills/` exposed once per machine, and upstream third-party plugins managed via each client's plugin manager) plus direct-checkout discovery notes for Gemini and cross-repo duplicate checks with `scripts/doctor.py`.
- **Updated [README.md](README.md):** Explicitly states not to fork the repo (clone beside your project and copy selectively) and summarizes the one-lead-thread operating model.
- **Updated [ADOPT_FOR_AGENTS.md](ADOPT_FOR_AGENTS.md):** Prompts agents during Step 1 to mine scattered operational rules from existing docs/code comments and real deployment or risk surfaces (auto-deploys, payments, migrations, outbound emails), and explicitly preserves unrelated untracked folders.
- **Updated [04. Review lanes](modules/04-review-lanes/README.md):** Added a lightweight single-provider / solo shortcut (fresh clean-context session pinned to the final SHA) for teams not yet using multiple model providers.

## 0.4.1

Adds a copyable, zero-dependency guidance health checker ([scripts/doctor.py](scripts/doctor.py)) that catches common rule drift in single repos and multi-repo HQs without modifying files or executing project code.

- **Added [scripts/doctor.py](scripts/doctor.py) and `test_doctor.py`:** Checks root `AGENTS.md`, `CLAUDE.md`/`.claude/CLAUDE.md`/`GEMINI.md` shadowing and bidirectional Option B bridges, broken relative Markdown links, dangling skill symlinks, skill frontmatter and cross-repo duplicate skill names. Supports `--base <ref>` for new-findings-only PR checks, `--working-tree` for local checks, and `--advisory` mode.
- **Updated [README.md](README.md) and [05. Memory & search](modules/05-memory-and-search/README.md):** Added copy-paste CLI and CI usage examples.
- **Fixed `scripts/prepare_release.py`:** Preserves leading dots in rewritten relative links (for example `.github/`).

Existing v0.4.0 adopters can copy `scripts/doctor.py` directly into their repo or HQ with no changes to existing files.

## 0.4.0

Agent Kit is now a **browse-and-copy blueprint and skills repository** instead of an installer-driven starter. Point your coding agent at `ADOPT_FOR_AGENTS.md`, let it inspect your existing setup first, and copy only the modules or skills that fill a real gap.

- **Breaking change — removed `scripts/install.py` and `templates/`:** Removed the installer script, `.agent-kit.json` manifest flow and `test_install.py` so nobody runs an installer by accident over an existing setup. Existing projects set up with v0.3.0 continue working as-is; keep or remove `.agent-kit.json` at your discretion and cherry-pick future updates from `modules/` and `skills/`.
- **Added [ADOPT_FOR_AGENTS.md](ADOPT_FOR_AGENTS.md):** Step-by-step adopt-first playbook for Claude Code, Codex, Gemini CLI and Cursor (read-only inventory, minimal recommendation, branch-only edits, fresh-session verification).
- **Added five independent `modules/`:** [01-project-map](modules/01-project-map/README.md) (including `CLAUDE.md` shadowing checks), [02-approval-gates](modules/02-approval-gates/README.md), [03-multi-repo-hq](modules/03-multi-repo-hq/README.md), [04-review-lanes](modules/04-review-lanes/README.md) and [05-memory-and-search](modules/05-memory-and-search/README.md) (including optional GBrain pairing and guidance health checks).
- **Added [examples/sample-hq/](examples/sample-hq/README.md):** Small fictional 3-repo HQ (`hq` + `garden-site` + `garden-editorial`) showing how hub rules, a project registry and repo-specific overrides connect.
- **Added [verify/checks.md](verify/checks.md) and `test_kit.py`:** Copy-paste fresh-session exercises (including brownfield non-regression) and automated link, frontmatter, leak and blueprint tests.
- **Kept unchanged:** `skills/project-handoff/SKILL.md`, `skills/project-memory/SKILL.md`, `routines/review-lessons.md` and optional `search/`.

## 0.3.0

Agent Kit provides project instructions, handoff and memory skills, a manual lesson review and optional local search. Use Python 3.11 or newer for the installer. No hosted service or provider account is required.

- Follow the [first-install walkthrough](README.md#install) to preview changes before applying them.
- Use the contributor guide and issue templates for small, reproducible improvements.
- Maintainers can prepare a tested ZIP, release notes and SHA-256 checksum locally. Publication is a separate step.
- The kit now includes the MIT license. Keep its notice with redistributed copies.

To undo an installation or upgrade, revert the corresponding commit in your project.
