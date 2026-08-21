# Security Policy

## Supported versions

This project is early alpha. Security fixes are applied to the current default branch.

## Reporting

Report suspected vulnerabilities through GitHub private vulnerability reporting when enabled. Do not open a public issue containing credentials, private Vault content, personal paths, or an exploit that exposes user data.

## Intended boundary

Agent Memory MD provides deterministic accidental-misuse controls for an allowlisted local Markdown memory tree:

- path traversal and managed-subpath symlink rejection;
- current-file hash checks before updates;
- revision checks for protected structured content;
- per-record write locks and atomic replacement;
- explicit dry-run versus `--apply` behavior;
- bounded retrieval and trust labels;
- conservative secret-like content checks;
- data/instruction separation markers.

It does not protect against malicious software or an Agent already able to execute arbitrary commands as the local user. It is not encrypted storage and should never contain credentials or highly sensitive personal material.

See [`skill/agent-memory/references/security-model.md`](skill/agent-memory/references/security-model.md) for the detailed model.
