# 05. Memory, search & guidance health

Keep project knowledge trustworthy across sessions and across agents without turning your rules into a bloated dump.

## Three separate homes (do not mix them)

| Kind of knowledge | Where it lives | How agents read it |
| --- | --- | --- |
| **Rules & gates** | Short `AGENTS.md` (plus client bridges such as `CLAUDE.md` or `GEMINI.md` where needed) | Loaded automatically every session by each configured client |
| **Decisions, lessons & skills** | Owning repo (`docs/DECISIONS.md`, `docs/solutions/`, `.agents/skills/`, regression tests) | Found on demand via search or links, then verified at the source |
| **Private operational data** | Existing app database, CRM, inbox or secrets manager | Accessed only through the app's approved tools — never indexed into shared search |

## Learning loop

Copy [skills/project-memory/SKILL.md](../../skills/project-memory/SKILL.md) and [routines/review-lessons.md](../../routines/review-lessons.md) into your repo or HQ:

- Trigger a quick review after an owner correction, failed check or pull request. Skip one-offs and clean runs.
- Prefer a **regression test** for repeatable bugs, a **skill update** for procedures, and a **decision record** for trade-offs.
- When a rule changes, update the original in place — or if history must stay, mark the old passage `superseded` and link directly to the replacement.
- Verify the lesson in a fresh session on a **different** example without hinting at the answer (see Check 4 in [verify/checks.md](../../verify/checks.md)).

## Choosing a search layer (pick one, or start with A)

- **Option A — Plain Git + `rg` (zero setup):** Enough for small setups with a handful of decision docs.
- **Option B — Built-in optional local search:** Use [search/README.md](../../search/README.md) (`search/search.py`) for zero-key keyword search (or optional local ONNX + pgvector semantic search on Linux) over an explicit allowlist of committed Markdown files. It flags passages containing `superseded` and masks email addresses.
- **Option C — External MCP memory (for example [GBrain](https://github.com/garrytan/gbrain)):** If you already use GBrain (or want a cross-client MCP server with `[[wikilink]]` graph traversal over local PGLite or Postgres), keep Agent Kit for operating rules/governance and let GBrain own memory retrieval. Record your GBrain setup in your project map and skip Option B.

## Lightweight guidance health checks (`scripts/doctor.py`)

As a multi-repo setup grows, rules drift quietly: broken links, `CLAUDE.md` or `GEMINI.md` files that shadow `AGENTS.md`, dangling skill symlinks or duplicated skills across repos. Copy [scripts/doctor.py](../../scripts/doctor.py) (Python 3.11+ standard library only, strictly read-only — never edits repos or runs project code):

```sh
# Check one repo (committed HEAD)
python3 -B scripts/doctor.py --repo .

# Nonblocking PR check (reports only NEW findings compared to origin/main)
python3 -B scripts/doctor.py --repo . --base origin/main --advisory

# Audit multiple repos in a personal HQ (also catches cross-repo duplicate skill names)
python3 -B scripts/doctor.py --repo ~/code/hq --repo ~/code/garden-site --repo ~/code/garden-editorial
```

Use `--working-tree` to check uncommitted local edits before committing. Keep the checker read-only: report findings, never auto-edit repositories or message people automatically.
