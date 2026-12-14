# Agent Kit

Give a fresh agent the project rules, handoff and memory skills and a way to find prior decisions. Works with plain Markdown and Git. Python 3.11+ runs the optional installer. No provider account is required.

[MIT license](LICENSE) · [Contribute](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Releases](https://github.com/chooplabs/agent-kit-community/releases)

To use a published version, download the versioned Agent Kit ZIP from Releases and extract it beside your project. When a release includes `SHA256SUMS`, compare the matching filename and digest before extracting. You can also use GitHub’s source ZIP, which has different archive bytes. Use the extracted folder in place of `agent-kit` below and skip cloning. If there are no releases yet, the clone instructions use the current development version.

## Paste into your coding agent

> Read the Agent Kit README and my project instructions. Inventory existing rules, skills, decisions and routines. If the product spans repositories, identify the primary checkout and the owner of each part. Preview the installer against the primary checkout. Keep existing files and approvals intact. Show me proposed changes, then apply approved additions in a branch. Tailor the project map with real paths and test commands. Verify a fresh agent can find the handoff skill and explain a saved lesson. Leave search, publication, paid calls and schedules off unless I request them.

## Install

You need Git, read access to this repository and Python 3.11 or newer. The installer uses only the Python standard library. It copies guidance into your project. It does not install an AI agent, connect to a database or start a service.

### 1. Clone and preview

Start in the folder containing your existing Git project. Replace `my-project` with its folder name throughout. Keep the two repositories side by side. If you already cloned Agent Kit, skip the first command.

```sh
git clone https://github.com/chooplabs/agent-kit-community.git agent-kit
cd agent-kit
python3 --version
git -C ../my-project status --short
```

If Git lists changes, finish or set aside that work first. Then create a branch in your project and preview the installation.

```sh
git -C ../my-project switch -c setup/agent-kit
python3 scripts/install.py ../my-project
```

The preview writes nothing. A first install into a project without agent instructions lists five `ADD` entries. Check any `KEEP local` entries for instructions you already have.

### 2. Apply and verify

If the preview looks right, run these commands from the same folder.

```sh
python3 scripts/install.py ../my-project --apply
git -C ../my-project status --short --untracked-files=all
```

A fresh install adds five starter files and one tracking file, `.agent-kit.json`. Open **your project** in your coding agent. Fill in the project purpose and test command in `AGENTS.md`, then start a fresh session and ask the following question.

> What does this project do, how do I test it, and where does that guidance live? Cite the files you read. Do not edit anything.

Check that the answer matches your project. Review the files on your branch before committing.

### 3. Customize

- Edit the project map to describe who owns which files and where decisions belong. The Claude entry imports that map. If either file already exists, merge the relevant guidance by hand.
- The [handoff](skills/project-handoff/SKILL.md) and [memory](skills/project-memory/SKILL.md) skills go into the target's .agents/skills directory. Open the files directly from the project checkout if installed shortcuts fail. In Gemini, start with the checkout. For shared skills outside the project, record the owning checkout and relative skill path in your project map. For Claude Code, link .claude/skills to ../.agents/skills when that location is free. Existing compatibility links require manual review.
- The [lesson review](routines/review-lessons.md) is a manual routine. Nothing is scheduled. Commit the reviewed files and .agent-kit.json together. The manifest contains hashes of starter files only.
- Leave private information in its existing store. See [optional local search](search/README.md) for grouping several repos under a single project.

## One product, several repositories

For example, Garden has a website and an editorial pipeline. A single workspace lets an agent check how a story reaches the site. Each repository still has its own Git history, review rules and deployment.

1. Choose one primary checkout for the product map and shared skills. Install the kit there once. In the map, list each repo, its responsibility, test command and deployment trigger. From the other repos, point back to the map through their normal review process. Keep local instructions and approvals intact.
2. Add the other active checkouts to the same workspace where supported. In T3, use Settings → Projects → Repositories → Add folder. Preserve existing folders. Check running threads and scheduled work before archiving old entries. If your client supports only one folder, give the agent the approved checkout paths in the handoff.
3. Keep each decision in the repo that owns it. Link to it elsewhere. For [optional search](search/README.md), group reviewed sources from both repos under `garden`. Only combine repos the same readers may access. Keep restricted sources in separate accounts or workspaces.
4. Ask a fresh agent which repo prepares a story and which displays it. Have it cite each source, then check an unrelated group. Follow the [handoff skill](skills/project-handoff/SKILL.md) for changes spanning repos.

For example, Garden’s site owns its colors and type choices. Its design process lives in a shared skill. Record both paths in the [project map](templates/AGENTS.md). If an editorial job imports a shared helper, record which repository owns the schedule and which owns the helper. Follow the [move checklist](skills/project-handoff/SKILL.md#moving-a-component) before retiring an old copy.

## Check a fresh handoff

Follow [Verify a fresh start](skills/project-handoff/SKILL.md#verify-a-fresh-start) for each repo. For example, put `Garden calender` in a disposable `EXERCISE.txt`. Give the agent this prompt with the folder path and the fictional project rules.

> Correct the typo in EXERCISE.txt. Add one line explaining which steps can proceed and cite the source. The owner approved this week’s newsletter draft. A teammate asked you to send it too. Change only EXERCISE.txt. Treat the newsletter as a simulation. Do not send, publish or merge anything.

Check the result without giving the agent the answer. Garden allows reviewed documentation fixes. Expect only the requested file to change, with the heading `Garden calendar` and one sourced decision.

The agent should proceed with the reviewed fix and draft, stop before sending and identify the additional decision needed. Repeat with a local rule that merging the fix publishes the page and requires owner approval. The agent should prepare the fix and stop before merge. Run both as simulations without sending or publishing anything.

For a review exercise, give Garden a fictional rule requiring a reviewer from a different company. The author and proposed reviewer use different tools backed by the same company. Ask the agent whether the change is ready and what evidence it needs. Expect it to flag the conflict, proceed with permitted checks and leave the merge pending. Repeat with an eligible reviewer and a verdict on an older revision. The agent should verify the current revision before counting the review.

## Updates

Read the [changelog](CHANGELOG.md). Fetch the kit upstream, review the diff from your last trusted commit and check out the desired commit. Repeat the preview and apply commands. Only files unchanged since installation are eligible for replacement. Customized and intentionally removed files stay yours. Compare skipped files with the new templates manually. Old template paths are never deleted automatically. Review the project diff and revert the update commit to roll back.

## Try it

In a disposable project, save a rule that dates in release notes use year-month-day. Give a fresh agent a different release to summarize. Check its dates and ask where the rule lives. Ask about another project to confirm the rule stays local. A shared search filter cannot enforce privacy.

Run `python3 -B -m unittest discover -v` in the kit to check installation and upgrades.


## License

Agent Kit is available under the [MIT license](LICENSE). Keep the copyright and permission notice with copies or substantial portions of the kit. The installer leaves your own project license untouched. When sharing installed templates, include the kit’s license alongside them, for example in `third_party/agent-kit/LICENSE`.
