# Repository instructions

- Keep the product runtime-neutral. Do not add product-specific adapters, directories, hooks, or documentation examples.
- Keep this repository safe to publish. Never add real Vault content, credentials, transcripts, absolute personal paths, or generated local state.
- Treat `skill/agent-memory/` as the installable package. It contains SKILL.md, references, and assets only — no executable code, no scripts directory. Keep repository-only docs and contributor tooling outside it.
- Require Obsidian Desktop and the official Obsidian CLI. Never add a direct-filesystem or headless fallback.
- The product is prompt rules plus official Obsidian CLI command recipes. Do not reintroduce an adapter, bundled scripts, a JSON protocol envelope, schema versions, migration machinery, or a test suite inside the skill.
- Policy lives in SKILL.md as instructions: the memory-folder allowlist, deterministic project routing, bounded bootstrap context, authority and evidence-based freshness, closeout lanes, and conservative secret handling.
- Automatic closeout must remain visible, restricted to the current project folder plus inbox, and must report human-looking notes instead of overwriting them.
- Every CLI recipe in SKILL.md and the references must have been verified against a real Obsidian CLI before being changed or added; record new CLI-behavior findings in the recipe's pitfall list rather than adding wrapper code.
- Run `python3 scripts/validate_skill.py`, `python3 scripts/check_public.py`, and `python3 scripts/package_skill.py --check` before claiming completion.
