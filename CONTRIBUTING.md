# Contributing

Contributions should preserve the project's small, local-first security boundary.

## Requirements

- Python 3.10+ standard library only in the core.
- No MCP, vector database, daemon, telemetry, automatic transcript capture, or silent memory write.
- Keep Markdown canonical and every derived artifact disposable.
- Keep `SKILL.md` concise and move detail to one-level references.
- Add synthetic tests for behavior changes, especially negative and boundary cases.
- Never commit real memory, credentials, private paths, transcripts, databases, caches, or generated indexes.

## Before opening a change

```bash
python3 -m py_compile skill/agent-memory/scripts/agent_memory.py
python3 -m unittest discover -s tests -v
python3 scripts/validate_skill.py skill/agent-memory
python3 scripts/check_public.py
python3 scripts/package_skill.py --check
```

For security-sensitive changes, include tests proving both the accepted path and the rejected path.
