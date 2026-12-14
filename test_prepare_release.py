from pathlib import Path
import hashlib
import subprocess
import tempfile
import zipfile
import unittest
from unittest.mock import patch

from scripts import prepare_release as release


class ReleaseTests(unittest.TestCase):
    def test_only_latest_version_and_its_notes(self):
        changelog = "# Changes\n\n## Unreleased\n\n## 0.4.0\n\nNew.\n\n## 0.3.0\nOld."
        self.assertEqual(release.release_notes(changelog), ("v0.4.0", "New."))

    def test_unready_changelog_never_falls_back_to_older_version(self):
        for first in ("Unreleased\nPending", "0.4.0\n", "v4\nBad version"):
            with self.subTest(first=first), self.assertRaises(ValueError):
                release.release_notes(f"## {first}\n## 0.3.0\nOld.")

    def test_rejects_moving_ref_and_existing_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "commit ID"):
                release.prepare("main", Path(tmp) / "new")
            with self.assertRaisesRegex(ValueError, "new directory"):
                release.prepare("a" * 40, Path(tmp))

    def test_rewrite_links_handles_angle_brackets_spaces_titles_and_repo(self):
        rev = "a" * 40
        notes = (
            "[A](<README.md>) [B](<docs/my guide.md#top>) "
            '[C](ADOPT_FOR_AGENTS.md "Adopt") '
            "[D](./CHANGELOG.md) [Dot](.github/pull_request_template.md) "
            "[Ext](https://example.org/x) [Anchor](#local)"
        )
        rewritten = release.rewrite_links(notes, rev, repo="example/kit")
        self.assertIn(f"[A](https://github.com/example/kit/blob/{rev}/README.md)", rewritten)
        self.assertIn(f"[B](https://github.com/example/kit/blob/{rev}/docs/my%20guide.md#top)", rewritten)
        self.assertIn(f'[C](https://github.com/example/kit/blob/{rev}/ADOPT_FOR_AGENTS.md "Adopt")', rewritten)
        self.assertIn(f"[D](https://github.com/example/kit/blob/{rev}/CHANGELOG.md)", rewritten)
        self.assertIn(f"[Dot](https://github.com/example/kit/blob/{rev}/.github/pull_request_template.md)", rewritten)
        self.assertIn("[Ext](https://example.org/x)", rewritten)
        self.assertIn("[Anchor](#local)", rewritten)
        with self.assertRaisesRegex(ValueError, "repository slug"):
            release.rewrite_links(notes, rev, repo="not a slug")


class CandidateTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", self.root, "-c", "commit.gpgsign=false", "-c", "tag.gpgSign=false",
             "-c", "user.name=Garden", "-c", "user.email=garden@example.org", *args],
            text=True,
        ).strip()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "repo"
        self.root.mkdir()
        self.target = Path(tmp.name) / "candidate"
        self.enterContext(patch.object(release, "ROOT", self.root))
        self.git("init", "-q")
        self.git("config", "core.autocrlf", "false")
        self.changelog = b"## 0.4.0\n[Adopt](ADOPT_FOR_AGENTS.md) and [Modules](README.md#what-you-can-copy)\n"
        (self.root / "CHANGELOG.md").write_bytes(self.changelog)
        self.git("add", "CHANGELOG.md")
        self.git("commit", "-qm", "Candidate")
        self.rev = self.git("rev-parse", "HEAD")

    def test_rehearsal_failure_leaves_no_candidate(self):
        with self.assertRaisesRegex(ValueError, "Missing release file: LICENSE"):
            release.prepare(self.rev, self.target)
        self.assertFalse(self.target.exists())

    def test_rehearsal_rejects_installer_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            kit = Path(tmp)
            for rel in release.REQUIRED_RELEASE_FILES:
                p = kit / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("ok\n", encoding="utf-8")
            inst = kit / "scripts/install.py"
            inst.parent.mkdir(parents=True, exist_ok=True)
            inst.write_text("print('legacy')\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unexpected installer script"):
                release.rehearse(kit)

    def test_destination_inside_checkout_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "outside the kit"):
            release.prepare(self.rev, self.root / "candidate")

    def test_dangling_output_link_is_rejected(self):
        try:
            self.target.symlink_to(self.target.parent / "missing", target_is_directory=True)
        except OSError as error:
            self.skipTest(f"Cannot create a test symlink: {error}")
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            release.prepare(self.rev, self.target)
        self.assertFalse(self.target.resolve().exists())

    def test_wrong_head_and_reused_version(self):
        self.git("tag", "v0.4.0")
        self.git("commit", "--allow-empty", "-qm", "Later")
        with self.assertRaisesRegex(ValueError, "Check out"):
            release.prepare(self.rev, self.target)
        with self.assertRaisesRegex(ValueError, "different commit"):
            release.prepare(self.git("rev-parse", "HEAD"), self.target)
        self.assertFalse(self.target.exists())

    def test_candidate_uses_committed_bytes_and_matching_checksum(self):
        self.git("tag", "-a", "v0.4.0", "-m", "Same revision")
        self.git("config", "core.autocrlf", "true")
        (self.root / "CHANGELOG.md").write_text("Local edit")
        # The real rehearsal runs this test too. Stub just that recursive step.
        with patch.object(release, "rehearse") as check:
            release.prepare(self.rev, self.target)
            check.assert_called_once()
        archive = self.target / "agent-kit-v0.4.0.zip"
        with zipfile.ZipFile(archive) as bundle:
            self.assertEqual(bundle.comment.decode(), self.rev)
            self.assertEqual(bundle.read("agent-kit/CHANGELOG.md"), self.changelog)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        self.assertEqual((self.target / "SHA256SUMS").read_text(), f"{digest}  {archive.name}\n")
        notes = (self.target / "RELEASE.md").read_text(encoding="utf-8")
        self.assertIn(f"Commit `{self.rev}`", notes)
        self.assertIn(f"https://github.com/chooplabs/agent-kit-community/blob/{self.rev}/ADOPT_FOR_AGENTS.md", notes)
        self.assertIn(f"https://github.com/chooplabs/agent-kit-community/blob/{self.rev}/README.md#what-you-can-copy", notes)


if __name__ == "__main__":
    unittest.main()
