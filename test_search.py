import os
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from search import search


class Search(unittest.TestCase):
    def test_keyword_search_uses_committed_group_and_flags_old_guidance(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            cache = home / ".cache/agent-kit-search"
            cache.mkdir(mode=0o700, parents=True)
            repo = home / "repo"
            repo.mkdir()

            def git(*args):
                subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)

            git("init")
            guide = repo / "guide.md"
            guide.write_text("Superseded dates\n\nUse ISO dates for release notes. editor@example.test\n")
            (repo / "other.md").write_text("Dates in another group")
            git("add", "guide.md", "other.md")
            git("-c", "user.name=Tester", "-c", "user.email=test@example.test",
                "-c", "commit.gpgsign=false", "commit", "-m", "fixture")
            guide.write_text("Dates in a draft")
            config = {"garden": {str(repo): ["guide.md"]}, "studio": {str(repo): ["other.md"]}}
            (cache / "sources.json").write_text(json.dumps(config))

            def query(*args):
                return subprocess.check_output(
                    [sys.executable, "-B", search.__file__, *args, "dates"],
                    env=dict(os.environ, HOME=folder), text=True)

            result = query("garden")
            self.assertIn("guide.md:3 @", result.splitlines()[0])
            self.assertIn("[email]", result)
            self.assertNotIn("example.test", result)
            self.assertNotIn("draft", result)
            self.assertNotIn("studio", result)
            self.assertIn("Verify the replacement", result)
            self.assertIn("[studio]", query("--text", "all"))
            self.assertFalse((cache / "data").exists())

    def test_code_comment_does_not_replace_heading(self):
        docs = list(search.passages("# Plan\n~~~sh\n# comment\n~~~\nUse dates"))
        self.assertEqual(docs[-1], (5, "Plan Use dates"))
        self.assertEqual(list(search.passages("#42 changed")), [(1, "#42 changed")])

    def test_one_product_spans_two_repos_and_excludes_another(self):
        with tempfile.TemporaryDirectory() as folder:
            config = {"garden": {}, "studio": {}}
            for name, group in [("site", "garden"), ("editorial", "garden"), ("audio", "studio")]:
                repo = Path(folder) / name
                repo.mkdir()
                (repo / "README.md").write_text(f"Story owner {name}")
                for args in (["init"], ["add", "README.md"],
                             ["-c", "user.name=Tester", "-c", "user.email=test@example.test",
                              "-c", "commit.gpgsign=false", "commit", "-m", "fixture"]):
                    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)
                config[group][str(repo)] = ["README.md"]

            docs = search.snapshot(config, ["garden"])
            hits = search.text_search(docs, "story owner")
            self.assertEqual({text for _, _, text in hits}, {"Story owner site", "Story owner editorial"})
            for group, source, text in hits:
                self.assertEqual(group, "garden")
                self.assertIn(f"/{text.split()[-1]}/README.md:1 @ ", source)
