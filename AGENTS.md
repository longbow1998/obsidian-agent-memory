# Repository instructions

- Keep this repository generic and safe to publish. Never add real Vault content, credentials, transcripts, absolute personal paths, or generated local state.
- Treat `skill/agent-memory/` as the installable package. Keep repository-only docs, tests, CI, and contributor tooling outside it.
- Use Python 3.10+ standard library only for the core CLI.
- Preserve dry-run-by-default writes, explicit approval semantics, path containment, symlink rejection, revision/CAS checks, bounded retrieval, and Markdown as the source of truth.
- Do not add MCP, vector databases, background services, hooks, telemetry, automatic transcript capture, or silent persistence without an explicit project decision.
- Add or update synthetic tests for every behavior change. Run the full verification commands from README before claiming completion.
