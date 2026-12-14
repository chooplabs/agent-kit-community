"""Read-only guidance health check for one repository or a multi-repo HQ.

Copy this script into your repo or HQ to catch broken Markdown links,
shadowed CLAUDE.md/GEMINI.md bridges, dangling or cyclic skill symlinks and
duplicate skills. Uses only the Python 3.11+ standard library and Git. Never
edits files or executes project code.
"""
import argparse
import os
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import unquote

# Directories skipped when scanning AGENTS.md / SKILL.md (links *into* archive/ etc. still resolve).
IGNORED_CHECK_DIRS = frozenset({"archive", "archives", "_retired", "fixtures", "node_modules", "vendor", ".git"})
# Giant build/VCS directories pruned during --working-tree traversal.
PRUNED_WALK_DIRS = frozenset({".git", "node_modules", ".venv", "venv", "__pycache__"})
LINK_RE = re.compile(r'\]\((<[^<>\n]+>|[^()\s]+)(?:\s+(?:"[^"]*"|\'[^\']*\'))?\)')
CHECKED_EXTS = (".md", ".py", ".sh", ".js", ".ts", ".json", ".yml", ".yaml")
SKILL_PARENT_DIRS = ("skills", ".agents/skills")
MAX_FILE_BYTES = 512_000
MAX_SYMLINK_DEPTH = 16


def strip_fenced_code(text):
    return re.sub(r"(?ms)^(```|~~~).*?^\1[^\n]*", "", text)


def git_output(repo, *args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(repo), *args],
        stderr=subprocess.PIPE,
    )


def load_git_entries(repo, rev):
    """Read committed tree entries from Git objects without touching the working tree."""
    raw = git_output(repo, "ls-tree", "-rz", rev)
    entries = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        meta, name_bytes = record.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        if kind == "blob":
            entries[name_bytes.decode("utf-8", errors="surrogateescape")] = (mode, oid)
    return entries


def read_git_blob(repo, oid):
    size = int(git_output(repo, "cat-file", "-s", oid).decode("ascii").strip())
    if size > MAX_FILE_BYTES:
        return None
    return git_output(repo, "cat-file", "blob", oid)


def load_working_entries(repo):
    """Read regular files and symlinks directly from disk without following directory links."""
    entries = {}
    for dirpath, dirnames, filenames in os.walk(repo, followlinks=False):
        rel_dir = Path(dirpath).relative_to(repo)
        kept = []
        for dname in sorted(dirnames):
            if dname in PRUNED_WALK_DIRS:
                continue
            full = Path(dirpath) / dname
            rel = (rel_dir / dname).as_posix()
            if full.is_symlink():
                entries[rel] = ("120000", full)
            else:
                kept.append(dname)
        dirnames[:] = kept
        for fname in sorted(filenames):
            full = Path(dirpath) / fname
            rel = (rel_dir / fname).as_posix()
            if full.is_symlink():
                entries[rel] = ("120000", full)
            elif full.is_file():
                entries[rel] = ("100644", full)
    return entries


def _has_dir(path, entries):
    prefix = path + "/"
    return any(key.startswith(prefix) for key in entries)


def resolve_path(path, entries, read_bytes):
    """Resolve symlinks (file and directory prefixes) inside entries with cycle and escape detection.

    Returns (status, resolved_path) where status is one of:
    'file', 'dir', 'missing', 'escape', 'cycle', 'unreadable'.
    """
    current = posixpath.normpath(path)
    if current == ".":
        return ("dir", ".")
    if current.startswith("/") or current == ".." or current.startswith("../"):
        return ("escape", current)

    seen_states = {current}
    hops = 0
    while True:
        parts = current.split("/")
        followed = False
        for i in range(len(parts)):
            prefix = "/".join(parts[: i + 1])
            entry = entries.get(prefix)
            if entry is None or entry[0] != "120000":
                continue
            hops += 1
            if hops > MAX_SYMLINK_DEPTH:
                return ("cycle", prefix)
            target_bytes = read_bytes(entry[1])
            if target_bytes is None:
                return ("unreadable", prefix)
            target = target_bytes.decode("utf-8", errors="replace")
            if target.startswith("/"):
                return ("escape", target)
            rest = parts[i + 1 :]
            joined = posixpath.join(posixpath.dirname(prefix), target, *rest)
            current = posixpath.normpath(joined)
            if current in seen_states:
                return ("cycle", prefix)
            seen_states.add(current)
            if current == ".":
                return ("dir", ".")
            if current.startswith("/") or current == ".." or current.startswith("../"):
                return ("escape", current)
            followed = True
            break
        if not followed:
            if current in entries and entries[current][0] != "120000":
                return ("file", current)
            if _has_dir(current, entries):
                return ("dir", current)
            return ("missing", current)


def _mentions_path(agents_text, bridge_path):
    return bool(re.search(rf"(?<![\w./-])(?:\./)?{re.escape(bridge_path)}(?!(?:\.\w|[\w/-]))", agents_text))


def _check_bridge(repo_label, bridge_path, expected_import, entries, read_bytes, read_text, agents_text):
    issues = set()
    parent = posixpath.dirname(bridge_path)
    if parent:
        p_status, p_resolved = resolve_path(parent, entries, read_bytes)
        if p_status == "missing":
            if parent in entries:
                issues.add(f"{repo_label}/{parent} dangling symlink to {p_resolved}")
            return issues
        if p_status == "file":
            return issues
        if p_status != "dir":
            issues.add(f"{repo_label}/{bridge_path} cannot be resolved ({p_status})")
            return issues
        direct_path = posixpath.normpath(posixpath.join(p_resolved, posixpath.basename(bridge_path)))
    else:
        direct_path = bridge_path
    if direct_path not in entries and not _has_dir(direct_path, entries):
        return issues

    status, resolved = resolve_path(bridge_path, entries, read_bytes)
    if status == "missing":
        if bridge_path not in entries:
            issues.add(f"{repo_label}/{bridge_path} dangling symlink to {resolved}")
        return issues
    if status == "dir":
        issues.add(f"{repo_label}/{bridge_path} points to a directory, expected a file")
        return issues
    if status != "file":
        if bridge_path not in entries:
            issues.add(f"{repo_label}/{bridge_path} cannot be resolved ({status})")
        return issues
    if resolved == "AGENTS.md":
        return issues
    ref = entries[resolved][1]
    text = read_text(ref)
    if text is None:
        return issues
    text = text.replace("\r\n", "\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if expected_import not in lines:
        issues.add(f"{repo_label}/{bridge_path} omits {expected_import} (may shadow AGENTS.md)")
    extra_lines = [line for line in lines if line != expected_import]
    if extra_lines and agents_text is not None and not _mentions_path(agents_text, bridge_path):
        issues.add(
            f"{repo_label}/{bridge_path} has local rules not referenced from AGENTS.md (non-native clients may miss them)"
        )
    return issues


def _strip_yaml_scalar(val):
    s = val.strip()
    if not s or s.startswith("#"):
        return ""
    if s[0] in ("'", '"'):
        quote = s[0]
        i = 1
        while i < len(s):
            ch = s[i]
            if quote == '"' and ch == "\\" and i + 1 < len(s):
                i += 2
                continue
            if quote == "'" and ch == "'" and i + 1 < len(s) and s[i + 1] == "'":
                i += 2
                continue
            if ch == quote:
                rest = s[i + 1 :].strip()
                if not rest or rest.startswith("#"):
                    return s[1:i].strip()
                break
            i += 1
    m = re.search(r"[ \t]+#", s)
    if m:
        s = s[: m.start()].strip()
    return s


def parse_frontmatter(fm):
    name, desc = None, None
    lines = fm.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line or line[0] in (" ", "\t", "#"):
            i += 1
            continue
        key, sep, val = line.partition(":")
        if not sep:
            i += 1
            continue
        key = key.strip()
        val = val.strip()
        if key == "name" and name is None:
            name = _strip_yaml_scalar(val) or None
        elif key == "description" and desc is None:
            if not val.startswith(("'", '"')) and _strip_yaml_scalar(val) in (">", "|", ">-", "|-", ">+", "|+"):
                parts = []
                j = i + 1
                while j < len(lines) and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
                    if lines[j].strip():
                        parts.append(lines[j].strip())
                    j += 1
                desc = " ".join(parts) or None
                i = j
                continue
            if val == "" or val.startswith("#"):
                parts = []
                j = i + 1
                while j < len(lines) and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
                    stripped = lines[j].strip()
                    if stripped and not stripped.startswith("#"):
                        parts.append(stripped)
                    j += 1
                joined = " ".join(parts)
                desc = _strip_yaml_scalar(joined) or None
                i = j
                continue
            desc = _strip_yaml_scalar(val) or None
        i += 1
    return name, desc


def inspect_entries(repo_label, entries, read_bytes, *, repo_key=None, skill_inventory=None):
    issues = set()
    identity = repo_label if repo_key is None else repo_key

    def read_text(ref):
        data = read_bytes(ref)
        if data is None:
            return None
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            return None

    # 1. Root AGENTS.md required as a non-empty regular file.
    agents_text = None
    if "AGENTS.md" not in entries:
        issues.add(f"{repo_label}/AGENTS.md missing")
    else:
        mode, ref = entries["AGENTS.md"]
        if mode == "120000":
            issues.add(f"{repo_label}/AGENTS.md should be a regular file, not a symlink")
        else:
            agents_text = read_text(ref)
            if agents_text is None or not agents_text.strip():
                issues.add(f"{repo_label}/AGENTS.md is empty or unreadable")

    # 2. Check client bridges for shadowing / hidden rules.
    for bridge_path, expected_import in (
        ("CLAUDE.md", "@AGENTS.md"),
        (".claude/CLAUDE.md", "@../AGENTS.md"),
        ("GEMINI.md", "@AGENTS.md"),
    ):
        issues.update(
            _check_bridge(repo_label, bridge_path, expected_import, entries, read_bytes, read_text, agents_text)
        )

    # 3. Check symlinks, links in AGENTS.md/SKILL.md, and skill frontmatter/duplicates.
    seen_bodies = {}
    for path, (mode, ref) in sorted(entries.items()):
        parts = path.split("/")
        if any(part in IGNORED_CHECK_DIRS for part in parts):
            continue

        # Check symlinks for entry points and skill paths.
        if mode == "120000":
            watched = (
                path in {"AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", "GEMINI.md"}
                or path.startswith(("skills/", ".agents/skills/", ".claude/skills/"))
                or path in {".agents/skills", ".claude/skills"}
            )
            if watched:
                status, detail = resolve_path(path, entries, read_bytes)
                if status == "unreadable":
                    issues.add(f"{repo_label}/{path} unreadable symlink")
                elif status == "escape":
                    issues.add(f"{repo_label}/{path} symlink escapes repository")
                elif status == "cycle":
                    issues.add(f"{repo_label}/{path} cyclic symlink")
                elif status == "missing":
                    issues.add(f"{repo_label}/{path} dangling symlink to {detail}")
            continue

        base = parts[-1]
        if base not in {"AGENTS.md", "SKILL.md"}:
            continue

        text = read_text(ref)
        if text is None:
            issues.add(f"{repo_label}/{path} invalid UTF-8 or exceeds {MAX_FILE_BYTES} bytes")
            continue
        text = text.replace("\r\n", "\n")

        # Check relative Markdown links (supports URL-encoded spaces and symlinked directories).
        body_no_code = strip_fenced_code(text)
        for raw in LINK_RE.findall(body_no_code):
            target = unquote(raw.strip("<>").split("#", 1)[0])
            if not target or "://" in target or target.startswith(("mailto:", "/")):
                continue
            if not target.endswith(CHECKED_EXTS):
                continue
            joined = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
            status, detail = resolve_path(joined, entries, read_bytes)
            if status == "escape":
                issues.add(f"{repo_label}/{path} link escapes repository: {target}")
            elif status == "cycle":
                issues.add(f"{repo_label}/{path} link hits cyclic symlink: {target}")
            elif status != "file":
                issues.add(f"{repo_label}/{path} broken link to {detail}")

        # Check skill frontmatter and duplicate bodies for skills/*/SKILL.md or .agents/skills/*/SKILL.md.
        if base == "SKILL.md" and len(parts) >= 3:
            parent_prefix = "/".join(parts[:-2])
            if parent_prefix in SKILL_PARENT_DIRS:
                skill_name = parts[-2]
                fm_match = re.match(r"^---\n(.*?)\n---(?:\n(.*))?$", text, flags=re.DOTALL)
                if fm_match is None:
                    issues.add(f"{repo_label}/{path} missing YAML frontmatter")
                    continue
                fm, skill_body = fm_match.group(1), fm_match.group(2) or ""
                parsed_name, parsed_desc = parse_frontmatter(fm)
                if parsed_name != skill_name:
                    issues.add(f"{repo_label}/{path} frontmatter name does not match folder {skill_name!r}")
                if not parsed_desc:
                    issues.add(f"{repo_label}/{path} missing frontmatter description")
                normalized = re.sub(r"\s+", " ", skill_body).strip()
                if not normalized:
                    issues.add(f"{repo_label}/{path} empty skill body")
                elif normalized in seen_bodies:
                    issues.add(f"{repo_label}/{path} duplicate skill body matching {seen_bodies[normalized]}")
                else:
                    seen_bodies[normalized] = f"{repo_label}/{path}"
                if skill_inventory is not None:
                    skill_inventory.setdefault(skill_name, []).append((identity, f"{repo_label}/{path}", normalized))

    return issues


def disambiguate_labels(repo_paths):
    resolved = [Path(p).resolve() for p in repo_paths]
    counts = {}
    for p in resolved:
        counts[p.name] = counts.get(p.name, 0) + 1
    labels = {}
    for p in resolved:
        if counts[p.name] == 1:
            labels[p] = p.name
        else:
            parent = p.parent.name
            labels[p] = f"{parent}/{p.name}" if parent else str(p)
    return resolved, labels


def inspect_repo(repo_path, *, rev="HEAD", working_tree=False, label=None, skill_inventory=None):
    repo = Path(repo_path).resolve()
    repo_label = repo.name if label is None else label
    repo_key = str(repo)
    if working_tree:
        entries = load_working_entries(repo)

        def read_bytes(path_obj):
            if path_obj.is_symlink():
                return path_obj.readlink().as_posix().encode("utf-8")
            if path_obj.stat().st_size > MAX_FILE_BYTES:
                return None
            return path_obj.read_bytes()

        return inspect_entries(repo_label, entries, read_bytes, repo_key=repo_key, skill_inventory=skill_inventory)

    entries = load_git_entries(repo, rev)
    return inspect_entries(
        repo_label,
        entries,
        lambda oid: read_git_blob(repo, oid),
        repo_key=repo_key,
        skill_inventory=skill_inventory,
    )


def cross_repo_skill_issues(skill_inventory):
    issues = set()
    for name, records in sorted(skill_inventory.items()):
        distinct_repos = {repo_key for repo_key, _, _ in records}
        if len(distinct_repos) > 1:
            sources = sorted({src for _, src, _ in records})
            issues.add(f"Duplicate skill name {name!r} across repositories: " + ", ".join(sources))
    return issues


def resolve_base_ref(repo, base_ref):
    try:
        return git_output(repo, "merge-base", base_ref, "HEAD").decode("ascii").strip()
    except subprocess.CalledProcessError:
        return base_ref


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", action="append", dest="repos", help="Repository path to inspect (repeatable; default .)")
    parser.add_argument("--base", help="Compare HEAD against this Git ref (merge-base) and report only new findings")
    parser.add_argument("--working-tree", action="store_true", help="Inspect files on disk instead of committed Git HEAD")
    parser.add_argument("--advisory", action="store_true", help="Always exit 0 even when findings are reported")
    args = parser.parse_args(argv)

    raw_repos = [Path(r) for r in (args.repos or ["."])]
    repos, labels = disambiguate_labels(raw_repos)
    if args.base:
        if len(repos) != 1 or args.working_tree:
            raise SystemExit("--base requires a single Git repository without --working-tree")
        repo = repos[0]
        try:
            base_rev = resolve_base_ref(repo, args.base)
            before = inspect_repo(repo, rev=base_rev, label=labels[repo])
            after = inspect_repo(repo, rev="HEAD", label=labels[repo])
        except (subprocess.CalledProcessError, OSError) as err:
            raise SystemExit(f"doctor: {repo}: cannot read Git revision ({err})") from None
        new_issues = sorted(after - before)
        print(
            f"Doctor ({labels[repo]}) — "
            f"{len(new_issues)} new, {len(after & before)} existing, {len(before - after)} resolved."
        )
        for item in new_issues:
            print(f"- {item}")
        return 0 if args.advisory or not new_issues else 1

    inventory = {}
    findings = set()
    for repo in repos:
        try:
            findings.update(
                inspect_repo(repo, working_tree=args.working_tree, label=labels[repo], skill_inventory=inventory)
            )
        except (subprocess.CalledProcessError, OSError) as err:
            raise SystemExit(f"doctor: {repo}: cannot inspect repository ({err})") from None
    findings.update(cross_repo_skill_issues(inventory))
    ordered = sorted(findings)
    print(f"Doctor ({len(repos)} repo{'s' if len(repos) != 1 else ''}) — {len(ordered)} finding(s).")
    for item in ordered:
        print(f"- {item}")
    return 0 if args.advisory or not ordered else 1


if __name__ == "__main__":
    raise SystemExit(main())
