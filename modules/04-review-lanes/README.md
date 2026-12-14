# 04. Review lanes & independent checks

Match review depth to real risk so doc fixes ship quickly while code and risky changes get genuine independent review.

## Review lanes

| Lane | What belongs here | Minimum bar |
| --- | --- | --- |
| **Light** | Docs, rules, skills, typos, broken links, tests, or tiny isolated fixes that do not touch money, secrets, deletes, user-facing output, deploys, CI or auth | Repo checks green + one quick read by a reviewer from a **different model company** than the author |
| **Full** | Product code, behavior changes, refactors and anything user-facing | Fresh branch/worktree, repo checks on the final commit SHA, and a full independent review from a **different model company** |
| **Risky** *(subset of Full)* | Auth, credentials, billing, data deletion, migrations, security, releases, CI/workflows, deploys/services | All Full checks + **two** independent reviewers from different model companies (neither matching the author) |

## Cross-company independence rule

Two different tools can run models from the same company. Compare the **company behind the actual model**, not just the CLI or editor name:

- An OpenAI-authored change is reviewed by Anthropic or Google (not another OpenAI model).
- An Anthropic-authored change is reviewed by OpenAI or Google.
- A Google-authored change is reviewed by Anthropic or OpenAI.

Additional rules to copy into your `AGENTS.md`:

- **Clean context:** Give the reviewer the current commit SHA, scope and test results without steering them toward approval.
- **Pin to the final SHA:** A review verdict on an older commit does not carry over after new edits.
- **Cap review loops:** Run up to 3 review rounds (initial + up to 2 scoped fix checks). If a P1 or P2 still remains, stop and escalate to the owner.
- **Never skip checks:** Record the exact commands run on the final SHA in the PR description.

## Single-provider / solo shortcut

Only using one AI provider? Keep the same lane split and run the review in a **fresh, clean-context session** (no prior authoring chat) pinned to the final commit SHA. For **Risky** changes, also require the owner's explicit approval since cross-company review is not available yet. Add cross-company reviews later when you adopt a second provider.

## Optional pairing with workflow plugins

Agent Kit does not bundle planning, debugging or code-review workflow skills. If you use an upstream plugin such as Compound Engineering (`/ce-plan`, `/ce-work`, `/ce-code-review`) or Superpowers, install it once through your agent's plugin manager and reference those commands from your lane rules.

Verify reviewer independence with Check 4 in [verify/checks.md](../../verify/checks.md).
