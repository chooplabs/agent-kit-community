# Agent Kit

Maintain a provider-independent blueprint and skills repository for new and existing projects.
Adopting or updating any module must preserve existing local instructions, files and approvals.

- Read [README.md](README.md) and [CHANGELOG.md](CHANGELOG.md) when present. Keep each module self-contained and copyable on its own.
- Do not add an automatic installer that modifies a user's project without review. Adoption happens by reading [ADOPT_FOR_AGENTS.md](ADOPT_FOR_AGENTS.md) and copying only what fits.
- Use fictional examples such as Garden and Studio. Exclude private data, credentials, personal preferences and host-specific paths.
- Keep optional features and external integrations optional. Never assume a provider, account, plugin or permission.
- Use explicit paths, pull requests, passing tests and independent review before merging.
- Ask the owner before changing scope, publishing, spending, deleting data or changing access.
- Run the standard library tests with Python 3.11 or newer. A merge deploys nothing.
