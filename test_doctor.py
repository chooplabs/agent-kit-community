"""Tests for the generic, copyable scripts/doctor.py guidance health checker."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts import doctor

KIT_ROOT = Path(__file__).resolve().parent


def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=Garden", "-c", "user.email=garden@example.org",
         "-c", "commit.gpgsign=false", *args],
        check=True,
        capture_output=True,
    )


def init_repo(path, files, symlinks=None):
    path.mkdir(parents=True, exist_ok=True)
    for rel, content in files.items():
        dest = path / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            dest.write_bytes(content)
        else:
            dest.write_text(content, encoding="utf-8")
    for rel, target in (symlinks or {}).items():
        dest = path / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.symlink_to(target)
    git(path, "init", "-q", "-b", "main")
    git(path, "add", ".")
    git(path, "commit", "-qm", "init")


class DoctorTests(unittest.TestCase):
    def test_agent_kit_itself_passes_cleanly(self):
        self.assertEqual(doctor.inspect_repo(KIT_ROOT, working_tree=True), set())

    def test_detects_shadowed_bridges_exact_path_matching_and_symlink_bridge(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "garden"
            # AGENTS.md mentions .claude/CLAUDE.md only — must NOT satisfy root CLAUDE.md.
            init_repo(
                repo,
                {
                    "AGENTS.md": "# Garden\nAlso read .claude/CLAUDE.md.\nSee [docs](missing.md).\n",
                    "CLAUDE.md": "@AGENTS.md\nRoot-only rule.\n",
                    ".claude/CLAUDE.md": "@../AGENTS.md\nNested rule.\n",
                    "local-gemini.md": "Hidden gemini rule.\n",
                },
                symlinks={"GEMINI.md": "local-gemini.md"},
            )
            issues = doctor.inspect_repo(repo)
            self.assertTrue(any("garden/CLAUDE.md has local rules not referenced from AGENTS.md" in i for i in issues), issues)
            self.assertFalse(any(".claude/CLAUDE.md" in i for i in issues), issues)
            self.assertTrue(any("garden/GEMINI.md omits @AGENTS.md" in i for i in issues), issues)
            self.assertTrue(any("broken link to missing.md" in i for i in issues), issues)

    def test_option_b_bidirectional_bridge_and_symlink_to_agents_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "nursery"
            init_repo(
                repo,
                {
                    "AGENTS.md": "# Nursery\nAlso read CLAUDE.md and .claude/CLAUDE.md.\n",
                    "CLAUDE.md": "@AGENTS.md\n\n- Run pytest.\n",
                    ".claude/CLAUDE.md": "@../AGENTS.md\n\n- Nested rule.\n",
                },
                symlinks={"GEMINI.md": "AGENTS.md"},
            )
            self.assertEqual(doctor.inspect_repo(repo), set())

    def test_symlinked_skill_directory_resolves_links_and_detects_cycles(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "garden"
            skill = "---\nname: handoff\ndescription: Transfer work.\n---\n# Handoff\nSteps.\n"
            init_repo(
                repo,
                {
                    "AGENTS.md": "# Garden\nSee [handoff](.claude/skills/handoff/SKILL.md).\n",
                    ".agents/skills/handoff/SKILL.md": skill,
                },
                symlinks={".claude/skills": "../.agents/skills"},
            )
            self.assertEqual(doctor.inspect_repo(repo), set())
            self.assertEqual(doctor.inspect_repo(repo, working_tree=True), set())

            # Self-referencing symlink cycle must be caught.
            cyclic = Path(tmp) / "cyclic"
            init_repo(cyclic, {"AGENTS.md": "# Cyclic\n"}, symlinks={".claude/skills": "skills"})
            issues = doctor.inspect_repo(cyclic)
            self.assertTrue(any("cyclic symlink" in i for i in issues), issues)

    def test_cross_repo_duplicate_detection_handles_identical_basenames(self):
        with tempfile.TemporaryDirectory() as tmp:
            r1 = Path(tmp) / "team1" / "site"
            r2 = Path(tmp) / "team2" / "site"
            skill = "---\nname: publish-check\ndescription: Check before shipping.\n---\n# Check\nVerify tests.\n"
            init_repo(r1, {"AGENTS.md": "# Site 1\n", ".agents/skills/publish-check/SKILL.md": skill})
            init_repo(r2, {"AGENTS.md": "# Site 2\n", ".agents/skills/publish-check/SKILL.md": skill})
            self.assertEqual(doctor.main(["--repo", str(r1), "--repo", str(r2)]), 1)
            repos, labels = doctor.disambiguate_labels([r1, r2])
            inv = {}
            for repo in repos:
                doctor.inspect_repo(repo, label=labels[repo], skill_inventory=inv)
            issues = doctor.cross_repo_skill_issues(inv)
            self.assertTrue(any("team1/site/.agents/skills/publish-check/SKILL.md" in i for i in issues), issues)
            self.assertTrue(any("team2/site/.agents/skills/publish-check/SKILL.md" in i for i in issues), issues)

    def test_crlf_and_quoted_frontmatter_pass_while_empty_description_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "win"
            crlf_ok = b'---\r\nname: "good-skill"\r\ndescription: Works on Windows.\r\n---\r\n# Good\r\nBody.\r\n'
            empty_desc = "---\ndescription:\nname: empty-desc\n---\n# Empty\nBody.\n"
            init_repo(repo, {
                "AGENTS.md": "# Win\n",
                ".agents/skills/good-skill/SKILL.md": crlf_ok,
                ".agents/skills/empty-desc/SKILL.md": empty_desc,
            })
            issues = doctor.inspect_repo(repo)
            self.assertFalse(any("good-skill" in i for i in issues), issues)
            self.assertTrue(any("empty-desc/SKILL.md missing frontmatter description" in i for i in issues), issues)

    def test_working_tree_allows_links_into_archive_and_url_encoded_spaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "garden"
            init_repo(repo, {
                "AGENTS.md": "# Garden\nSee [old](archive/old.md) and [guide](two%20words.md).\n```\n[ignore](nope.md)\n```\n",
                "archive/old.md": "# Old\n[broken-in-archive](gone.md)\n",
                "two words.md": "# Guide\n",
            })
            self.assertEqual(doctor.inspect_repo(repo), set())
            self.assertEqual(doctor.inspect_repo(repo, working_tree=True), set())

    def test_base_diff_uses_merge_base_and_handles_git_errors_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "garden"
            init_repo(repo, {
                "AGENTS.md": "# Garden\nSee [old](old-missing.md).\n",
                "CLAUDE.md": "@AGENTS.md\n",
            })
            base_rev = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            self.assertEqual(doctor.main(["--repo", str(repo), "--base", base_rev]), 0)
            (repo / "AGENTS.md").write_text("# Garden\nSee [old](old-missing.md) and [new](new-missing.md).\n")
            git(repo, "add", "AGENTS.md")
            git(repo, "commit", "-qm", "add broken link")
            self.assertEqual(doctor.main(["--repo", str(repo), "--base", base_rev]), 1)
            self.assertEqual(doctor.main(["--repo", str(repo), "--base", base_rev, "--advisory"]), 0)

            # Invalid ref and non-Git directory exit cleanly with SystemExit, not CalledProcessError.
            with self.assertRaisesRegex(SystemExit, "cannot read Git revision"):
                doctor.main(["--repo", str(repo), "--base", "does-not-exist"])
            non_git = Path(tmp) / "plain"
            non_git.mkdir()
            with self.assertRaisesRegex(SystemExit, "cannot inspect repository"):
                doctor.main(["--repo", str(non_git)])

    def test_bridge_dot_slash_bak_directory_target_and_symlinked_claude_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Valid [rules](./CLAUDE.md) passes; CLAUDE.md.bak must NOT satisfy CLAUDE.md.
            ok_repo = Path(tmp) / "dotslash"
            init_repo(ok_repo, {
                "AGENTS.md": "# Ok\nSee [rules](./CLAUDE.md).\n",
                "CLAUDE.md": "@AGENTS.md\nLocal rule.\n",
            })
            self.assertEqual(doctor.inspect_repo(ok_repo), set())

            bak_repo = Path(tmp) / "bak"
            init_repo(bak_repo, {
                "AGENTS.md": "# Bak\nOld copy in CLAUDE.md.bak.\n",
                "CLAUDE.md": "@AGENTS.md\nLocal rule.\n",
            })
            bak_issues = doctor.inspect_repo(bak_repo)
            self.assertTrue(any("CLAUDE.md has local rules" in i for i in bak_issues), bak_issues)

            # CLAUDE.md pointing to a directory must be flagged; .claude -> config/CLAUDE.md must be checked.
            dir_repo = Path(tmp) / "dirbridge"
            init_repo(
                dir_repo,
                {
                    "AGENTS.md": "# Dir\n",
                    "docs/note.md": "hi\n",
                    "config/CLAUDE.md": "Hidden nested rule.\n",
                },
                symlinks={"CLAUDE.md": "docs", ".claude": "config"},
            )
            dir_issues = doctor.inspect_repo(dir_repo)
            self.assertTrue(any("CLAUDE.md points to a directory" in i for i in dir_issues), dir_issues)
            self.assertTrue(any(".claude/CLAUDE.md omits @../AGENTS.md" in i for i in dir_issues), dir_issues)

            # Dangling bridge behind a symlinked directory must be reported.
            dangling_dir = Path(tmp) / "danglingbridge"
            init_repo(
                dangling_dir,
                {"AGENTS.md": "# Dangling\n", "config/keep.md": "ok\n"},
                symlinks={".claude": "config", "config/CLAUDE.md": "gone.md"},
            )
            dangling_issues = doctor.inspect_repo(dangling_dir)
            self.assertTrue(any(".claude/CLAUDE.md dangling symlink" in i for i in dangling_issues), dangling_issues)

            # Escaping/cyclic .claude parent symlinks and real CLAUDE.md/ directories must be reported.
            escape_parent = Path(tmp) / "escapeparent"
            init_repo(escape_parent, {"AGENTS.md": "# Esc\n"}, symlinks={".claude": "../outside"})
            esc_issues = doctor.inspect_repo(escape_parent)
            self.assertTrue(any(".claude/CLAUDE.md cannot be resolved (escape)" in i for i in esc_issues), esc_issues)

            cycle_parent = Path(tmp) / "cycleparent"
            init_repo(cycle_parent, {"AGENTS.md": "# Cyc\n"}, symlinks={".claude": ".claude"})
            cyc_issues = doctor.inspect_repo(cycle_parent)
            self.assertTrue(any(".claude/CLAUDE.md cannot be resolved (cycle)" in i for i in cyc_issues), cyc_issues)

            real_dir_bridge = Path(tmp) / "realdirbridge"
            init_repo(real_dir_bridge, {"AGENTS.md": "# RealDir\n", "CLAUDE.md/file.md": "nested\n"})
            rdb_issues = doctor.inspect_repo(real_dir_bridge)
            self.assertTrue(any("CLAUDE.md points to a directory" in i for i in rdb_issues), rdb_issues)

    def test_frontmatter_ignores_nested_keys_rejects_empty_quotes_and_allows_multiline(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "fm"
            nested_only = "---\nmetadata:\n  name: wrong\n  description: nested only\nname: nested-only\n---\n# Nested\nOne.\n"
            empty_quotes = '---\nname: empty-quotes\ndescription: ""\n---\n# Empty quotes\nTwo.\n'
            indented_empty = '---\nname: indented-empty\ndescription:\n  ""\n---\n# Indented empty\nThree.\n'
            comment_only = "---\nname: comment-only\ndescription:\n  # not a real description\n---\n# Comment only\nFour.\n"
            quoted_empty_comment = '---\nname: quoted-empty-comment\ndescription:\n  "" # placeholder\n---\n# Quoted empty comment\nFour-B.\n'
            multiline_ok = "---\nname: multi-ok # trailing comment\ndescription:\n  Spans two lines\n  cleanly.\n---\n# Multiline\nFive.\n"
            init_repo(repo, {
                "AGENTS.md": "# FM\n",
                ".agents/skills/nested-only/SKILL.md": nested_only,
                ".agents/skills/empty-quotes/SKILL.md": empty_quotes,
                ".agents/skills/indented-empty/SKILL.md": indented_empty,
                ".agents/skills/comment-only/SKILL.md": comment_only,
                ".agents/skills/quoted-empty-comment/SKILL.md": quoted_empty_comment,
                ".agents/skills/multi-ok/SKILL.md": multiline_ok,
            })
            issues = doctor.inspect_repo(repo)
            self.assertTrue(any("nested-only/SKILL.md missing frontmatter description" in i for i in issues), issues)
            self.assertFalse(any("nested-only/SKILL.md frontmatter name" in i for i in issues), issues)
            self.assertTrue(any("empty-quotes/SKILL.md missing frontmatter description" in i for i in issues), issues)
            self.assertTrue(any("indented-empty/SKILL.md missing frontmatter description" in i for i in issues), issues)
            self.assertTrue(any("comment-only/SKILL.md missing frontmatter description" in i for i in issues), issues)
            self.assertTrue(any("quoted-empty-comment/SKILL.md missing frontmatter description" in i for i in issues), issues)
            self.assertFalse(any("multi-ok" in i for i in issues), issues)

    def test_detects_dangling_and_escaping_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "garden"
            repo.mkdir()
            (repo / "AGENTS.md").write_text("# Garden\n")
            (repo / ".claude/skills").mkdir(parents=True)
            try:
                (repo / ".claude/skills/broken").symlink_to("../../.agents/skills/missing")
                (repo / ".claude/skills/escape").symlink_to("/etc/hosts")
            except OSError as err:
                self.skipTest(f"Cannot create symlink: {err}")
            issues = doctor.inspect_repo(repo, working_tree=True)
            self.assertTrue(any("dangling symlink" in i for i in issues), issues)
            self.assertTrue(any("escapes repository" in i for i in issues), issues)


if __name__ == "__main__":
    unittest.main()
