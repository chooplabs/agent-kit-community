# Optional local search

For one trusted Linux or macOS user whose projects may all share guidance. Labels filter results. Anyone using the account can read all sources. Never include secrets, restricted records or private exports. Read the actual project instructions before acting.

## Start with keywords

Use Git and Python 3.11+ on Linux or macOS. No model or database is required.

```sh
umask 077
mkdir -p "$HOME/.cache/agent-kit-search"
```

Save this example as sources.json inside that directory. Substitute your own local repositories and tracked files. Use absolute paths or a leading tilde.

```json
{
  "garden": {"~/code/site": ["AGENTS.md"], "~/code/editorial": ["README.md"]},
  "studio": {"~/code/studio": ["AGENTS.md"]}
}
```

Update your checkouts to the desired trusted revisions first. Search reads committed HEAD only. It never updates branches or uses uncommitted changes. Git may retrieve missing objects in a partial clone. From the kit directory run:

```sh
python3 search/search.py --text garden "Where do we record decisions?"
python3 search/search.py all "How do I run tests?"
```

Keyword mode is automatic on macOS and when the model is absent. Use `--text` to force it. Both modes show up to five results. Within those results passages mentioning “superseded” appear last with a warning. Other old rules can still appear. Verify the current document and any replacement links. Email masking cannot make sensitive files safe to share.

## Optional semantic search on Linux

You also need PostgreSQL 16 binaries on PATH, pgvector installed for that version and a private home folder with a short, simple path. Run as an ordinary user. Use a dedicated Python environment.

```sh
python3 -m pip install numpy onnxruntime tokenizers 'psycopg[binary]'
umask 077
cache="$HOME/.cache/agent-kit-search"
mkdir -p "$cache"
base=https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/751bff37182d3f1213fa05d7196b954e230abad9
curl -fsSL "$base/onnx/model_quantized.onnx" -o "$cache/model_quantized.onnx"
curl -fsSL "$base/tokenizer.json" -o "$cache/tokenizer.json"
```

With the model installed, repeat the query without `--text`. The first semantic query creates a private on-demand database with one pgvector table. Each query reconciles the selected projects, verifies the local model files and returns up to five passages with a source and commit. Unchanged vectors are reused. Only the first 256 tokens of each passage affect ranking. Check original documents if a result looks incomplete. Search failure requires direct source inspection.

If interrupted, verify no query is active and use pg_ctl status on the cache's data directory. Stop only that instance before retrying. To rebuild, move the stopped data directory aside and repeat an all-project query. No background job or hosted database is required.
