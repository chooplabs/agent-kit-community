# Contributing to Agent Kit

Help a new agent get useful work done in a project it has never seen, without breaking setups people already maintain. A confusing instruction, a broken link, a missing brownfield edge case or a clearer worked example makes a good first contribution.

## Start with a small example

Use the bug report or improvement form in GitHub Issues when available. Describe the outcome you expected and the smallest fictional example that shows the problem. For a new module or a change to the kit's scope, discuss the idea before writing code.

Use fictional projects such as Garden and Studio. Keep real client files, private prompts, credentials, local paths and raw logs out of examples, screenshots and issues. Report sensitive problems privately to a maintainer. Never post a working secret.

## Propose a change

1. Fork the repository if available, then clone your fork. With existing write access, use a branch in your clone.
2. Start from the current `main` branch and create a topic branch, for example `git switch -c docs/garden-example`.
   - Edit individual building blocks under `modules/`.
   - Edit reusable skills under `skills/`.
   - Edit the worked multi-repo example under `examples/sample-hq/`.
   - Keep [AGENTS.md](AGENTS.md) focused on work inside this kit repository itself.
3. Keep every module self-contained, plain Markdown and copyable on its own. Do not add an automatic installer or third-party runtime dependencies for the core kit. For a bug, add a test in `test_kit.py`, `test_search.py` or `test_prepare_release.py` that would have caught it.
4. From the kit root with Python 3.11 or newer, run the checks below. For a module or adoption-playbook change, test both a clean disposable repo and one with pre-existing rules using [verify/checks.md](verify/checks.md).
5. Push your branch and open a pull request against `main`. Describe the problem, what you tested and any effect on users who copied earlier versions. Include a short note under `Unreleased` in [CHANGELOG.md](CHANGELOG.md) (add the heading above the latest version if needed) for user-facing changes. Leave version selection to the maintainer.

```sh
python3 -B -m unittest discover -v
git diff --check
```

A maintainer checks the final revision, test results and independent review before merging. Existing approval rules still apply. A merge does not publish a release. See [RELEASING.md](RELEASING.md).
