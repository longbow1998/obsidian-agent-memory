# Security Policy

## Supported versions

This project is early alpha. Security fixes apply to the current default branch.

## Reporting

Use GitHub private vulnerability reporting when available. Do not open a public issue containing credentials, private Vault content, personal paths, or an exploit that exposes user data.

## Intended boundary

Obsidian Agent Memory requires Obsidian Desktop and the official Obsidian CLI. It restricts its automatic operations to one configured Vault-relative memory folder and delegates canonical storage to official Obsidian APIs.

Existing-note updates use `Vault.process()` with an expected hash checked inside its atomic callback. New-note writes use `Vault.create()` for exact create-if-absent behavior. Applied writes are read back and verified. A timed-out eval is accepted only if a bounded native readback matches the exact proposed hash.

Evidence-qualified closeout may automatically maintain the current Git project's schema-1 managed notes and may route low-confidence material to `inbox/`. It cannot automatically write active global memory or overwrite ordinary human-authored notes. Automatic targets, diffs, partial failures, and result counts remain visible; there is no background daemon or transcript capture.

The adapter additionally provides:

- managed-note and manifest schema validation plus preview-first migration;
- protocol-v1 JSON envelopes with stable expected-error codes;
- dry-run versus explicit `--apply` behavior;
- validated Vault-relative project and destination paths;
- bounded regular-file evidence and content fingerprints;
- descriptive-versus-normative authority and freshness gates;
- bounded retrieval and data/instruction separation;
- conservative secret-like content checks before write, read, or closeout diff;
- structured eval-result validation.

It does not provide encryption or sandbox software that can already execute arbitrary commands as the local user. Never store credentials or highly sensitive personal data in Agent memory.

Git can provide durable history, but the adapter never tracks or pushes memory automatically. Review repository visibility and staged content before committing Vault notes.

See [`skill/agent-memory/references/security-model.md`](skill/agent-memory/references/security-model.md) for details.
