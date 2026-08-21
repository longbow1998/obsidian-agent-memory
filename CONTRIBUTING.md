# Contributing

Contributions should preserve the small Obsidian-native boundary.

## Requirements

- Obsidian Desktop and official Obsidian CLI are the only canonical Vault backend.
- Python 3.10+ standard library only for the thin adapter.
- Delegate search, Properties, Bases, reads, creation, and atomic updates to official Obsidian capabilities.
- Do not reintroduce Vault crawling, a general YAML parser, lock directories, a filesystem writer, in-file revisions, duplicate History, MCP, databases, daemons, telemetry, hidden transcript capture, or unreported persistence.
- Keep automatic closeout evidence-qualified, limited to the current project plus inbox, visible in command output, and unable to overwrite ordinary notes.
- Keep runtime integration generic; do not add per-runtime adapters or directories.
- Add synthetic tests for behavior changes and real integration coverage for Obsidian API changes.
- Version managed-note/manifest changes, provide preview-first migration, and preserve protocol-v1 JSON envelope compatibility.
- Add or update evaluation scenarios when automatic capture, routing, authority, or no-memory policy changes.
- Never commit real memory, credentials, private paths, transcripts, caches, or generated indexes.

## Verification

```bash
python3 -m py_compile \
  skill/agent-memory/scripts/agent_memory.py \
  tests/test_agent_memory.py \
  tests/test_obsidian_integration.py
python3 -m unittest discover -s tests -v
python3 scripts/evaluate_memory.py --check
python3 scripts/validate_skill.py skill/agent-memory
python3 scripts/check_public.py
python3 scripts/package_skill.py --check
```

On a configured development machine, also run:

```bash
AGENT_MEMORY_INTEGRATION=1 \
  python3 -m unittest tests.test_obsidian_integration -v
```
