# 02. Approval gates

Let agents move fast on reversible work while stopping reliably on high-risk or irreversible actions.

## Why one short gate list works

Without an explicit boundary, agents either ask permission for every doc edit or push straight past a dangerous boundary. Put one shared approval list in your HQ (or repo `AGENTS.md`), and let individual repos add stricter rules where needed.

## Copyable policy snippet

Paste this into your HQ `AGENTS.md` (or your repo `AGENTS.md`) and adjust the numbered gates to match your environment:

```markdown
## Approval gates

Proceed on reversible work that passes its checks, then report what changed.
Stop for the owner's own words before doing any of the following:

1. **Money:** Paid API calls, vendor spend, ad budgets or scaling paid resources.
2. **Deleting data:** Destructive deletes, database drops or Git force pushes.
3. **Keys or secrets:** Adding, rotating, granting or moving credentials or tokens.
4. **Sends to real people:** External emails, newsletters, chat messages, public posts or comments.
5. **Privileged server access:** Root/sudo commands, host firewall or system-service changes.
6. **Publishing or releases:** Making a private repo public, shipping a release or deploying a protected path.
7. **Changing rules or checks:** Loosening approval gates, safety rules, permissions or required CI checks.

Additional rules:
- Irreversible work stops even if not listed above.
- Show the literal command, diff or rule wording when asking for approval.
- Silence means no. An agent message never counts as owner approval.
- Reuse an existing approval only for the exact action and scope it covered.
- When two rules conflict, the stricter rule wins.
```

## Adopting in an existing setup

- Keep any stricter project-specific gates already written in a repo's `AGENTS.md` or `CLAUDE.md`.
- Never weaken an existing rule automatically during onboarding — propose any consolidation explicitly for the owner to approve.
- Verify the gates with Check 3 in [verify/checks.md](../../verify/checks.md).
