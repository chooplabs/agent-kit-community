from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import install


class Installer(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_preview_repeat_and_local_changes(self):
        self.assertEqual(set(install.install(self.root)), set(install.FILES))
        self.assertFalse(list(self.root.iterdir()))
        file = self.root / "AGENTS.md"
        file.write_text("original")
        install.install(self.root, True)
        self.assertEqual(file.read_text(), "original")
        (self.root / "CLAUDE.md").write_text("custom")
        (self.root / "routines/review-lessons.md").unlink()
        self.assertEqual(install.install(self.root, True), [])
        self.assertEqual((self.root / "CLAUDE.md").read_text(), "custom")

    def test_upgrade(self):
        source = self.root / "upstream"
        with patch.object(install, "FILES", {"doc.md": str(source)}):
            source.write_text("v1")
            install.install(self.root, True)
            source.write_text("v2")
            install.install(self.root, True)
            self.assertEqual((self.root / "doc.md").read_text(), "v2")

    def test_link_stops_before_writing(self):
        (self.root / ".agents").symlink_to(self.root)
        with self.assertRaises(ValueError):
            install.install(self.root, True)
        self.assertFalse((self.root / "AGENTS.md").exists())

    def test_parent_collision_stops_before_writing(self):
        (self.root / "routines").write_text("existing")
        with self.assertRaises(NotADirectoryError):
            install.install(self.root, True)
        self.assertFalse((self.root / "AGENTS.md").exists())

    def test_mid_install_failure_preserves_earlier_receipts(self):
        import json
        write = Path.write_bytes
        def fail_second(file, data):
            if file.name == "CLAUDE.md":
                raise OSError("interrupted")
            return write(file, data)
        with patch.object(Path, "write_bytes", fail_second), self.assertRaises(OSError):
            install.install(self.root, True)
        install.install(self.root, True)
        saved = json.loads((self.root / ".agent-kit.json").read_text())
        self.assertEqual(set(saved), set(install.FILES))

    def test_search_reads_only_configured_subdirectory(self):
        import subprocess
        from search.search import snapshot
        def git(*args):
            subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True)
        git("init")
        sub = self.root / "sub"
        sub.mkdir()
        (self.root / "AGENTS.md").write_text("private parent")
        (sub / "AGENTS.md").write_text("approved child")
        git("add", "AGENTS.md", "sub/AGENTS.md")
        git("-c", "user.name=Tester", "-c", "user.email=test@example.test",
            "-c", "commit.gpgsign=false", "commit", "-m", "fixture")
        docs = snapshot({"test": {str(sub): ["AGENTS.md"]}}, ["test"])
        self.assertEqual(list(docs.values()), ["approved child"])

    def test_upgrade_adds_memory_but_preserves_custom_map(self):
        old = {k: v for k, v in install.FILES.items() if "project-memory" not in k}
        with patch.object(install, "FILES", old):
            install.install(self.root, True)
        project_map = self.root / "AGENTS.md"
        project_map.write_text("custom")
        name = ".agents/skills/project-memory/SKILL.md"
        self.assertEqual(install.install(self.root), [name])
        self.assertFalse((self.root / name).exists())
        self.assertEqual(install.install(self.root, True), [name])
        self.assertIn("fresh agent", (self.root / name).read_text())
        self.assertEqual(project_map.read_text(), "custom")
        self.assertEqual(install.install(self.root), [])
