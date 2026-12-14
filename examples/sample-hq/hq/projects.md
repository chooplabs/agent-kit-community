# Project map

| Project | Purpose | Local path | Test command | Merge effect | Rules |
| --- | --- | --- | --- | --- | --- |
| `hq` | Shared rules, project map and cross-project skills | `~/code/hq` | `git diff --check` | Updates shared guidance only | [AGENTS.md](AGENTS.md) |
| `garden-site` | Public Garden website and styling | `~/code/garden-site` | `npm test` | Deploys production site | [garden-site/AGENTS.md](../garden-site/AGENTS.md) |
| `garden-editorial` | Story drafts and weekly newsletter prep | `~/code/garden-editorial` | `python3 -m unittest` | Updates pipeline code; never sends live email | [garden-editorial/AGENTS.md](../garden-editorial/AGENTS.md) |
