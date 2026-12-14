"""Build and rehearse a local release from a trusted, reviewed Git commit."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]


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


def rehearse(kit, project):
    """Run the shipped tests and installer outside the working checkout."""
    def run(*args):
        subprocess.run([sys.executable, "-B", *args], cwd=kit, check=True)

    for name in ("LICENSE", "README.md", "test_install.py", "test_search.py"):
        if not (kit / name).is_file() or not (kit / name).stat().st_size:
            raise ValueError(f"Missing release file: {name}")
    run("-m", "unittest", "discover", "-v")
    project.mkdir()
    run("scripts/install.py", project)
    if any(project.iterdir()):
        raise ValueError("Preview changed the project")
    run("scripts/install.py", project, "--apply")
    for name in ("AGENTS.md", "CLAUDE.md", ".agent-kit.json", "routines/review-lessons.md",
                 ".agents/skills/project-handoff/SKILL.md", ".agents/skills/project-memory/SKILL.md"):
        if not (project / name).is_file():
            raise ValueError(f"Installer omitted {name}")
    local = project / "AGENTS.md"
    local.write_text("Garden uses ISO dates.\n")
    removed = project / "routines/review-lessons.md"
    removed.unlink()
    run("scripts/install.py", project, "--apply")
    if local.read_text() != "Garden uses ISO dates.\n" or removed.exists():
        raise ValueError("Upgrade did not preserve local changes")


def prepare(revision, destination):
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Use the full reviewed commit ID")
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
        notes = notes.replace("](README.md#", f"](https://github.com/chooplabs/agent-kit-community/blob/{revision}/README.md#")
        rehearse(kit, stage / "garden")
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
    args = parser.parse_args()
    prepare(args.revision, args.destination)
    print(f"Prepared locally in {args.destination}. Nothing published.")
