# Contributing

Contributions should preserve the prompt-native, Obsidian-native boundary.

## Requirements

- Obsidian Desktop and the official Obsidian CLI are the only canonical Vault backend.
- The skill ships no executable code: SKILL.md, references, and assets only.
- Delegate search, Properties, Bases, reads, and writes to official Obsidian CLI capabilities.
- Do not reintroduce an adapter, bundled scripts, a JSON protocol, schema versions, migration machinery, Vault crawling, a general YAML parser, in-file revisions, duplicate History, MCP, databases, daemons, telemetry, hidden transcript capture, or unreported persistence.
- Policy (folder allowlist, routing, confidence lanes, freshness, secret handling) lives in SKILL.md as instructions.
- Keep automatic closeout visible, limited to the current project folder plus inbox, and reporting human-looking notes instead of overwriting them.
- Keep runtime integration generic; do not add per-runtime adapters or directories.
- Re-verify every changed CLI recipe against a real Obsidian CLI and record new behavior findings in the pitfall list.
- Never commit real memory, credentials, private paths, transcripts, caches, or generated indexes.

## Verification

```bash
python3 scripts/validate_skill.py skill/agent-memory
python3 scripts/check_public.py
python3 scripts/package_skill.py --check
```
