"""Optional local search over explicitly shared Markdown at local Git revisions."""
import json
import re
import shutil
import argparse
import fcntl
import hashlib
import os
from contextlib import contextmanager
from pathlib import Path
import subprocess
import sys

CACHE = Path.home() / ".cache/agent-kit-search"
PG = Path(shutil.which("pg_ctl") or "pg_ctl").resolve().parent
MODEL = "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"
VOCAB_SHA256 = "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0"

def passages(text):
    heading, paragraph = "", ""
    start = 1
    fence = None
    # Operational guides sometimes include inbox addresses in otherwise useful rules.
    text = re.sub(r"[\w.+%-]+@[\w.-]+\.[a-zA-Z]{2,}", "[email]", text)
    for line, raw in enumerate([*text.splitlines(), ""], 1):
        content = raw.strip()
        marker = content[:3]
        delimiter = marker in ("```", "~~~") and fence in (None, marker)
        title = not fence and bool(re.match(r"^#{1,6}\s", raw))
        boundary = not content or title or delimiter or content == "---"
        if paragraph and (boundary or len(paragraph) + len(content) > 720):
            yield start, (heading + " " + paragraph).strip()
            paragraph = ""
        if delimiter:
            fence = None if fence else marker
        elif title:
            heading = raw.lstrip("# ").strip()
        elif not boundary:
            if not paragraph:
                start = line
            paragraph = (paragraph + " " + content).strip()


def snapshot(config, groups):
    docs = {}
    for group in groups:
        for folder, files in config[group].items():
            repo = Path(folder).expanduser().resolve(strict=True)
            def git(*args):
                return subprocess.check_output(["git", "-C", repo, *args], text=True)
            sha = git("rev-parse", "--verify", "HEAD^{commit}").strip()
            for name in files:
                if not name.endswith(".md") or Path(name).is_absolute() or ".." in Path(name).parts:
                    raise ValueError(f"Expected a relative Markdown path: {name}")
                entry = git("--literal-pathspecs", "ls-tree", sha, "--", name)
                if not entry.startswith(("100644 blob ", "100755 blob ")):
                    raise ValueError(f"Missing or linked file: {name}")
                blob = entry.split()[2]
                for line, body in passages(git("cat-file", "blob", blob)):
                    docs[group, f"{repo}/{name}:{line} @ {sha}"] = body
    return docs


def encoder():
    import numpy as np
    import onnxruntime as rt
    from tokenizers import Tokenizer

    for name, digest in [("model_quantized.onnx", MODEL), ("tokenizer.json", VOCAB_SHA256)]:
        if hashlib.sha256((CACHE / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected model file: " + name)
    tokenizer = Tokenizer.from_file(str(CACHE / "tokenizer.json"))
    tokenizer.enable_padding()
    tokenizer.enable_truncation(max_length=256)
    options = rt.SessionOptions()
    options.intra_op_num_threads = 2
    session = rt.InferenceSession(str(CACHE / "model_quantized.onnx"), sess_options=options,
                                  providers=["CPUExecutionProvider"])

    def encode(texts):
        batch = tokenizer.encode_batch(texts)
        mask = np.array([item.attention_mask for item in batch])
        states = session.run(None, {"input_ids": np.array([item.ids for item in batch]),
                                    "attention_mask": mask, "token_type_ids": np.zeros_like(mask)})[0]
        pooled = (states * mask[:, :, None]).sum(1)
        return (pooled / np.linalg.norm(pooled, axis=1, keepdims=True)).tolist()

    return encode


@contextmanager
def database():
    import psycopg

    if not str(CACHE).replace("/", "").replace("-", "").replace("_", "").replace(".", "").isalnum():
        raise ValueError("Use a simple home path without spaces or shell punctuation")
    data = CACHE / "data"
    # Do not inherit application connection settings in this CLI.
    for key in list(os.environ):
        if key.startswith("PG"):
            del os.environ[key]
    if not data.exists():
        subprocess.run([PG / "initdb", "-D", data, "--auth-local=peer", "--auth-host=reject",
                        "--locale=C.UTF-8"], stdout=subprocess.DEVNULL, check=True)
    ctl = [PG / "pg_ctl", "-D", data, "-s", "-w"]
    subprocess.run([*ctl, "start", "-l", CACHE / "server.log", "-o",
                    f"-h '' -k {CACHE} -p 55439"], check=True)
    try:
        with psycopg.connect(host=str(CACHE), port=55439, dbname="postgres") as db:
            db.execute("CREATE EXTENSION IF NOT EXISTS vector")
            db.execute("""CREATE TABLE IF NOT EXISTS passages (
                project text, digest text, embedding vector(384) NOT NULL,
                PRIMARY KEY (project, digest))""")
            yield db
    finally:
        subprocess.run([*ctl, "stop", "-m", "fast"], check=True)


def search(db, docs, groups, question, encode):
    # Citations and text always come from this snapshot, never the cache.
    current = {}
    for (group, url), text in docs.items():
        digest = hashlib.sha256((MODEL + VOCAB_SHA256 + text).encode()).hexdigest()
        current[group, digest] = url, text
    existing = set(db.execute("SELECT project,digest FROM passages WHERE project=ANY(%s)", (groups,)))
    missing = list(current.keys() - existing)
    with db.cursor() as cur:
        for i in range(0, len(missing), 16):
            batch = missing[i:i+16]
            vectors = encode([current[key][1] for key in batch])
            cur.executemany("INSERT INTO passages VALUES (%s,%s,%s::vector)",
                            [(g, h, str(v)) for (g, h), v in zip(batch, vectors, strict=True)])
        cur.executemany("DELETE FROM passages WHERE project=%s AND digest=%s",
                        list(existing - current.keys()))
    rows = db.execute("""SELECT project,digest FROM passages WHERE project=ANY(%s)
                         ORDER BY embedding <=> %s::vector, project, digest LIMIT 5""",
                      (groups, str(encode([question])[0])))
    return [(g, *current[g, h]) for g, h in rows]


def text_search(docs, question):
    """Match distinct words in current passages without a model or database."""
    def words(value):
        return set(re.findall(r"\w+", value.casefold()))

    terms = words(question) - set("a an and are do for how i in is of on the to we what where who".split())
    matches = []
    for (group, url), text in docs.items():
        score = len(terms & words(text))
        if score:
            filename = url.rsplit("/", 1)[-1].split(".md")[0]
            matches.append((-score, -len(terms & words(filename)), len(text), group, url, text))
    return [(g, url, text) for _, _, _, g, url, text in sorted(matches)[:5]]


def review_matches(results):
    """Keep the same five hits and citations. A partial replacement can still matter."""
    def marked(row):
        return bool(re.search(r"\bsuperseded\b", row[2], re.IGNORECASE))

    for row in sorted(results, key=marked):
        group, url, text = row
        if marked(row):
            text = "[Mentions superseded guidance. Verify the replacement before use.] " + text
        yield group, url, text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group")
    parser.add_argument("question")
    parser.add_argument("--text", action="store_true", help="Search without a model or database")
    args = parser.parse_args()
    if not args.question.strip():
        parser.error("Enter a question")
    config = json.loads((CACHE / "sources.json").read_text())
    if not config or "all" in config:
        raise ValueError("Configure project names. The name all is reserved.")
    groups = list(config) if args.group == "all" else [args.group]
    os.umask(0o077)
    CACHE.mkdir(mode=0o700, parents=True, exist_ok=True)
    if CACHE.is_symlink() or CACHE.stat().st_uid != os.getuid() or CACHE.stat().st_mode & 0o077:
        raise PermissionError("Expected a private cache directory")
    with (CACHE / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        docs = snapshot(config, groups)
        if args.text or sys.platform == "darwin" or not (CACHE / "model_quantized.onnx").exists():
            results = text_search(docs, args.question)
        else:
            if not shutil.which("pg_ctl"):
                raise ValueError("Add PostgreSQL binaries to PATH or use --text")
            encode = encoder()
            with database() as db:
                results = search(db, docs, groups, args.question, encode)
    if not results:
        print("No matching guidance. Check the owning repository directly.")
    for project, url, text in review_matches(results):
        print(f"[{project}] {url}\n{text}\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"Search unavailable. Check current sources directly. {error}")
