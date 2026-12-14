"""Verify Agent Kit's browse-and-copy structure, links, skills and hygiene."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent

REQUIRED_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "ADOPT_FOR_AGENTS.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "RELEASING.md",
    "LICENSE",
    "routines/review-lessons.md",
    "skills/project-handoff/SKILL.md",
    "skills/project-memory/SKILL.md",
    "modules/01-project-map/README.md",
    "modules/01-project-map/AGENTS.md",
    "modules/01-project-map/CLAUDE.md",
    "modules/02-approval-gates/README.md",
    "modules/03-multi-repo-hq/README.md",
    "modules/04-review-lanes/README.md",
    "modules/05-memory-and-search/README.md",
    "examples/sample-hq/README.md",
    "examples/sample-hq/hq/AGENTS.md",
    "examples/sample-hq/hq/CLAUDE.md",
    "examples/sample-hq/hq/projects.md",
    "examples/sample-hq/garden-site/AGENTS.md",
    "examples/sample-hq/garden-site/CLAUDE.md",
    "examples/sample-hq/garden-editorial/AGENTS.md",
    "examples/sample-hq/garden-editorial/CLAUDE.md",
    "verify/checks.md",
    "scripts/doctor.py",
    "test_doctor.py",
    "search/README.md",
    "search/search.py",
)

CLAUDE_BRIDGES = (
    "CLAUDE.md",
    "modules/01-project-map/CLAUDE.md",
    "examples/sample-hq/hq/CLAUDE.md",
    "examples/sample-hq/garden-site/CLAUDE.md",
    "examples/sample-hq/garden-editorial/CLAUDE.md",
)

HOST_PATH_RE = re.compile(r"(?:/home/|/Users/|[A-Za-z]:\\Users\\)[A-Za-z0-9._-]+")


def strip_fenced_code(text):
    return re.sub(r"(?ms)^(```|~~~).*?^\1[^\n]*", "", text)


class KitStructureTests(unittest.TestCase):
    def test_no_automatic_installer_ships(self):
        for removed in ("scripts/install.py", "test_install.py", ".agent-kit.json", "templates"):
            self.assertFalse((ROOT / removed).exists(), f"Unexpected installer artifact: {removed}")

    def test_required_modules_examples_and_docs_exist(self):
        for rel in REQUIRED_FILES:
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"Missing required file: {rel}")
            self.assertGreater(path.stat().st_size, 0, f"Empty required file: {rel}")

    def test_claude_bridges_point_to_agents_md(self):
        for rel in CLAUDE_BRIDGES:
            self.assertEqual((ROOT / rel).read_text(encoding="utf-8").strip(), "@AGENTS.md", rel)

    def test_all_relative_markdown_links_resolve(self):
        link_re = re.compile(r'\]\((<[^<>\n]+>|[^()\s]+)(?:\s+(?:"[^"]*"|\'[^\']*\'))?\)')
        for md in sorted(ROOT.rglob("*.md")):
            if ".git" in md.parts:
                continue
            body = strip_fenced_code(md.read_text(encoding="utf-8"))
            for raw in link_re.findall(body):
                target = raw.strip("<>").split("#", 1)[0]
                if not target or "://" in target or target.startswith(("mailto:", "/")):
                    continue
                resolved = (md.parent / target).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken relative link in {md.relative_to(ROOT)}: {raw}",
                )
                self.assertTrue(
                    resolved.is_relative_to(ROOT),
                    f"Relative link escapes kit root in {md.relative_to(ROOT)}: {raw}",
                )

    def test_skills_have_valid_frontmatter_and_unique_bodies(self):
        seen = {}
        skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skills), 2)
        for skill in skills:
            text = skill.read_text(encoding="utf-8")
            match = re.match(r"^---\n(.*?)\n---\n(.*)", text, flags=re.DOTALL)
            self.assertIsNotNone(match, f"Missing YAML frontmatter in {skill.relative_to(ROOT)}")
            fm, body = match.group(1), match.group(2)
            name_match = re.search(r"^name:\s*(\S+)\s*$", fm, flags=re.MULTILINE)
            desc_match = re.search(r"^description:\s*(\S.*)$", fm, flags=re.MULTILINE)
            self.assertIsNotNone(name_match, f"Missing name in {skill.relative_to(ROOT)}")
            self.assertEqual(name_match.group(1), skill.parent.name)
            self.assertIsNotNone(desc_match, f"Missing description in {skill.relative_to(ROOT)}")
            normalized_body = re.sub(r"\s+", " ", body).strip()
            self.assertGreater(len(normalized_body), 0, f"Empty skill body: {skill.relative_to(ROOT)}")
            self.assertNotIn(normalized_body, seen, f"Duplicate skill body: {skill.relative_to(ROOT)}")
            seen[normalized_body] = skill

    def test_no_host_specific_home_paths(self):
        for path in sorted(ROOT.rglob("*")):
            if ".git" in path.parts or not path.is_file():
                continue
            if path.suffix not in {".md", ".py", ".json", ".yml", ".yaml"}:
                continue
            text = path.read_text(encoding="utf-8")
            match = HOST_PATH_RE.search(text)
            self.assertIsNone(
                match,
                f"Host-specific path {match.group(0) if match else ''} in {path.relative_to(ROOT)}",
            )


if __name__ == "__main__":
    unittest.main()
