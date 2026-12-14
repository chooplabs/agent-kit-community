"""Install or refresh reviewed starter files without replacing local edits."""
import argparse
import hashlib
import json
from tempfile import NamedTemporaryFile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "AGENTS.md": "templates/AGENTS.md",
    "CLAUDE.md": "templates/CLAUDE.md",
    ".agents/skills/project-handoff/SKILL.md": "skills/project-handoff/SKILL.md",
    ".agents/skills/project-memory/SKILL.md": "skills/project-memory/SKILL.md",
    "routines/review-lessons.md": "routines/review-lessons.md",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def install(folder, apply=False):
    target = folder.resolve(strict=True)
    if not target.is_dir() or target == ROOT or ROOT in target.parents:
        raise ValueError("Choose an existing project directory outside the kit")
    state = target / ".agent-kit.json"
    if state.is_symlink() or any((target / part).is_symlink()
                                 for name in FILES
                                 for part in [Path(name), *Path(name).parents]):
        raise ValueError("Linked destinations require manual review")
    saved = json.loads(state.read_text()) if state.exists() else {}
    changes = {}
    for name, source in FILES.items():
        dest = target / name
        for parent in dest.relative_to(target).parents:
            if (target / parent).exists() and not (target / parent).is_dir():
                raise NotADirectoryError(target / parent)
        data = (ROOT / source).read_bytes()
        if dest.exists():
            old = digest(dest.read_bytes())
            if old == digest(data):
                continue
            if old != saved.get(name):
                print("KEEP local", name)
                continue
        elif name in saved:
            print("KEEP removed", name)
            continue
        changes[name] = data
        print("UPDATE" if dest.exists() else "ADD", name)
    if apply and changes:
        for name, data in changes.items():
            dest = target / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            saved[name] = digest(data)
            with NamedTemporaryFile("w", dir=target, delete=False) as tmp:
                tmp.write(json.dumps(saved, sort_keys=True, indent=2) + "\n")
            Path(tmp.name).replace(state)
    return list(changes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    install(args.project, args.apply)
