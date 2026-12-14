# Preparing an Agent Kit release

The [changelog](CHANGELOG.md) describes changes. Only a published [GitHub release](https://github.com/chooplabs/agent-kit-community/releases) identifies a downloadable release. Older changelog entries may have no corresponding tag.

## Prepare a candidate

1. Group ready changes in a release pull request. Replace the `Unreleased` heading with the proposed version. Use a patch for compatible fixes, a minor version for new capabilities, and call out breaking changes and manual migration steps explicitly. Keep the Git tag in the form `vX.Y.Z`.
2. Summarize what changed for users, which modules or skills changed so adopters can cherry-pick updates, and how to undo a change. Link the contributing pull requests and credit contributors by their public GitHub handles where appropriate.
3. Use the existing checks and independent review. Identify the exact merged commit and compare its contents with the reviewed change. Do not select a moving branch as the release target.

## Prepare the release locally

Use a clean checkout of the trusted, reviewed commit. The preparation tool runs code from that commit. Never run it on an unreviewed submission. Inspect the changes first. From the kit root, set `REV` to the full 40-character commit ID you verified. Choose a new output directory outside this repository with an existing parent.

```sh
python3 -B scripts/prepare_release.py "${REV:?Set REV to the reviewed commit}" ../agent-kit-candidate
```

The tool checks that `HEAD` matches the commit, archives the exact bytes of committed files, reads the latest numbered changelog entry and rehearses the extracted copy. It verifies the required kit files, confirms no automatic installer script ships, runs the full standard-library test suite (including link, skill, worked-example and search checks), and rejects a local version tag pointing elsewhere. Check remote tags separately before publishing. It creates no tag, makes no GitHub request and does not publish.

Review the versioned ZIP, `SHA256SUMS` and `RELEASE.md` together. The checksum applies only to the prepared ZIP. Check the notes against the included changes and verify the rewritten GitHub links and repository slug (use `--repo` if preparing a release for a separate public distribution repository). Prepare the final bundle again at the actual merged commit, even if a squash merge preserved the file contents.

## Publish only with owner approval

Ask the owner to approve the version, exact commit and publication. First check the remote tag and existing releases. Stop if the tag points elsewhere or the version is already published. Use an authorized release mechanism to tag the approved commit and draft the release on GitHub. Use the reviewed `RELEASE.md` as the description. Attach the versioned ZIP and `SHA256SUMS` from the same final build, check both attachments and publish the approved draft. Keep unfinished versions marked as prereleases. GitHub provides [source archives](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) for each tag.

Verify the published tag resolves to the approved commit. Download both attachments, verify the ZIP against `SHA256SUMS` and run `python3 -B -m unittest discover -v` inside the extracted folder. Record the release URL and result on the release pull request. For a defective release, document the affected versions, point users to the last working version and prepare a corrected release. Users who adopted a module can revert their own Git branch or commit.
