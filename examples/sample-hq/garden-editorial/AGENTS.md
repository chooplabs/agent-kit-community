# Garden Editorial

Drafts stories and prepares the weekly Garden newsletter. Follow the shared rules in [Garden HQ](../hq/AGENTS.md) plus the repo-specific rules below.

## Ownership

| Component | Source to edit | Used by | Proof |
| --- | --- | --- | --- |
| Story & newsletter drafts | `pipelines/` | Output read by [Garden Site](../garden-site/AGENTS.md) | `python3 -m unittest` |
| Editorial lessons | `docs/DECISIONS.md` | Agents drafting stories | Fresh-session check on a new story |

## Repo-specific rules

- **Drafts only:** Agents may prepare and update newsletter drafts, but **never send** an email or newsletter without the owner's explicit approval in the current thread.
- Keep subscriber lists and private reader notes in the email service — never copy them into Git or shared search.
- Verify public facts and dates against the primary source before saving a draft.
