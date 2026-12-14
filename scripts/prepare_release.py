"""Build and rehearse a local release from a trusted, reviewed Git commit."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPO = "chooplabs/agent-kit-community"
REPO_RE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")
LINK_RE = re.compile(r'\]\((<[^<>\n]+>|[^()\s]+)((?:\s+(?:"[^"]*"|\'[^\']*\'))?)\)')

REQUIRED_RELEASE_FILES = (
    "LICENSE",
    "README.md",
    "ADOPT_FOR_AGENTS.md",
    "CHANGELOG.md",
    "verify/checks.md",
    "routines/review-lessons.md",
    "skills/project-handoff/SKILL.md",
    "skills/project-memory/SKILL.md",
    "scripts/doctor.py",
    "test_doctor.py",
    "test_kit.py",
    "test_search.py",
    "test_prepare_release.py",
)


def release_notes(changelog):
    sections = re.split(r"^## +", changelog, flags=re.MULTILINE)
    for section in sections[1:]:
        version, _, notes = section.partition("\n")
        if version.strip() == "Unreleased" and not notes.strip():
            continue
        if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version) or not notes.strip():
            break
        return "v" + version, notes.strip()
    raise ValueError("Give the latest changelog entry a version and release notes")


def rehearse(kit):
    """Verify the extracted release copy outside the working checkout."""
    for name in REQUIRED_RELEASE_FILES:
        if not (kit / name).is_file() or not (kit / name).stat().st_size:
            raise ValueError(f"Missing release file: {name}")
    if (kit / "scripts/install.py").exists():
        raise ValueError("Unexpected installer script in release")
    subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-v"], cwd=kit, check=True)


def rewrite_links(notes, revision, repo=DEFAULT_REPO):
    if not REPO_RE.fullmatch(repo):
        raise ValueError("Use owner/name for the GitHub repository slug")

    def replace(match):
        raw, title = match.group(1), match.group(2)
        dest = raw[1:-1] if raw.startswith("<") and raw.endswith(">") else raw
        if dest.startswith(("http://", "https://", "mailto:", "#")):
            return match.group(0)
        path, sep, anchor = dest.partition("#")
        encoded = quote(path.removeprefix("./"), safe="/-_.~")
        suffix = f"#{quote(anchor, safe='-_.~')}" if sep else ""
        return f"](https://github.com/{repo}/blob/{revision}/{encoded}{suffix}{title})"

    return LINK_RE.sub(replace, notes)


def prepare(revision, destination, repo=DEFAULT_REPO):
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Use the full reviewed commit ID")
    if not REPO_RE.fullmatch(repo):
        raise ValueError("Use owner/name for the GitHub repository slug")
    if destination.is_symlink():
        raise ValueError("Choose a new directory, not a symbolic link")
    destination = destination.resolve()
    if destination.is_relative_to(ROOT) or destination.exists():
        raise ValueError("Choose a new directory outside the kit")
    git = ["git", "--no-replace-objects", "-C", ROOT]
    if subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != revision:
        raise ValueError("Check out the reviewed commit before preparing it")
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp)
        output = stage / "release"
        output.mkdir()
        archive = stage / "kit.zip"
        # Raw Git blobs avoid checkout line endings and local archive attributes.
        entries = subprocess.check_output([*git, "ls-tree", "-rz", revision])
        with zipfile.ZipFile(archive, "x") as bundle:
            bundle.comment = revision.encode()
            for entry in entries.rstrip(b"\0").split(b"\0"):
                metadata, path = entry.split(b"\t", 1)
                mode, kind, oid = metadata.decode().split()
                if kind != "blob" or mode not in ("100644", "100755"):
                    raise ValueError(f"Expected a regular file: {path!r}")
                if b"\\" in path or any(part in (b"", b".", b"..") for part in path.split(b"/")):
                    raise ValueError(f"Invalid archive path: {path!r}")
                info = zipfile.ZipInfo("agent-kit/" + path.decode("utf-8"))
                info.create_system = 3
                info.external_attr = int(mode, 8) << 16
                bundle.writestr(info, subprocess.check_output([*git, "cat-file", "blob", oid]))
        with zipfile.ZipFile(archive) as source:
            source.extractall(stage)
        kit = stage / "agent-kit"
        tag, notes = release_notes((kit / "CHANGELOG.md").read_text(encoding="utf-8"))
        if subprocess.check_output([*git, "tag", "--list", tag]):
            tagged = subprocess.check_output([*git, "rev-parse", f"refs/tags/{tag}^{{commit}}"], text=True)
            if tagged.strip() != revision:
                raise ValueError(f"{tag} already names a different commit")
        notes = rewrite_links(notes, revision, repo=repo)
        rehearse(kit)
        name = f"agent-kit-{tag}.zip"
        checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
        archive.rename(output / name)
        (output / "SHA256SUMS").write_text(f"{checksum}  {name}\n")
        (output / "RELEASE.md").write_text(
            f"# Agent Kit {tag}\n\n{notes}\n\nCommit `{revision}`\n", encoding="utf-8")
        output.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision")
    parser.add_argument("destination", type=Path)
    parser.add_argument("--repo", default=DEFAULT_REPO)
    args = parser.parse_args()
    prepare(args.revision, args.destination, repo=args.repo)
    print(f"Prepared locally in {args.destination}. Nothing published.")
