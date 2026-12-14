# Contributing to Agent Kit

Help a new agent get useful work done in a project it has never seen. A confusing instruction, a small reproducible bug or a missing test makes a good first contribution.

## Start with a small example

Use the bug report or improvement form in GitHub Issues when available. Describe the outcome you expected and the smallest example that shows the problem. For a new integration or a change to the kit's scope, discuss the idea before writing code.

Use fictional projects such as Garden. Keep real client files, private prompts, credentials, local paths and raw logs out of examples, screenshots and issues. Report sensitive problems privately to a maintainer. Never post a working secret.

## Propose a change

1. Fork the repository if available, then clone your fork. With existing write access, you can instead use a branch in your clone. If neither is available, share a reproduction through the project’s existing feedback channel.
2. Start from the current main branch. Create a topic branch, for example `git switch -c docs/garden-example`. Work in the kit checkout. To change the installed project map, edit [the template](templates/AGENTS.md). The root [AGENTS.md](AGENTS.md) guides work on the kit itself.
3. Keep the change focused. Use plain Markdown and the Python standard library where possible. Keep optional features optional. For a bug, include a test that would have caught it.
4. From the kit root with Python 3.11 or newer, run the checks below. Use a disposable project for the [install walkthrough](README.md#install). For a template or installer change, edit one installed file, preview again and confirm that applying the update preserves your edit.
5. Push your branch and open a pull request against `main`. Describe the problem, what you tested and any effect on existing installs. Include a short note under Unreleased in the [changelog](CHANGELOG.md) (add the heading above the latest version if needed) for user-facing changes. Leave version selection to the maintainer.

```sh
python3 -B -m unittest discover -v
git diff --check
```

A maintainer checks the final revision, test results and independent review before merging. Existing approval rules still apply. A merge does not publish a release. See [the release guide](RELEASING.md).
