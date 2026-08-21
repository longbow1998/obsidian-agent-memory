# Repository instructions

- Keep the product runtime-neutral. Do not add product-specific adapters, directories, hooks, or documentation examples.
- Keep this repository safe to publish. Never add real Vault content, credentials, transcripts, absolute personal paths, or generated local state.
- Treat `skill/agent-memory/` as the installable package. Keep repository-only docs, tests, CI, and contributor tooling outside it.
- Require Obsidian Desktop and the official Obsidian CLI. Never add a direct-filesystem or headless fallback.
- Delegate Vault discovery, search, Properties, Bases, reads, creation, and atomic updates to official Obsidian CLI/API capabilities.
- Do not reintroduce custom Vault crawling, general YAML parsing, lock directories, atomic filesystem writers, in-file revisions, duplicate History, reconciliation, MCP, databases, daemons, telemetry, hidden transcript capture, or unreported persistence.
- Retain only thin policy concerns: allowlisted paths, project routing, bounded data output, authority/freshness, evidence fingerprints, closeout lanes, approval/dry-run, expected-hash checks inside `Vault.process()`, and conservative secret handling.
- Automatic closeout must remain visible, evidence-qualified, restricted to the current project plus inbox, and unable to overwrite ordinary notes.
- Managed-note and manifest changes require explicit schema versions and preview-first migration; every command must preserve the protocol-v1 JSON envelope.
- Automatic-memory policy changes require evaluation-corpus coverage in addition to unit and real Obsidian tests.
- Add or update synthetic unit tests and the gated real-Obsidian integration test for every behavior change. Run the README verification commands before claiming completion.
