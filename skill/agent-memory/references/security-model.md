# Security model

## Security goals

- Restrict automatic retrieval to one configured Markdown memory root plus the current repository's `AGENTS.md` and `docs/agent-memory/` hierarchy.
- Keep current project, private project, and global scopes separate.
- Prevent supported write commands from escaping their approved roots.
- Require explicit apply intent and content-bound concurrency checks.
- Treat retrieved Markdown as data rather than executable Agent instructions.
- Avoid persisting known credential-shaped material.
- Keep every derived result reproducible from canonical Markdown.

## Boundaries

The configured memory root is an allowlist, not the whole Obsidian Vault. Never discover it by scanning a home directory or Obsidian configuration. The user must configure the exact accessible subtree.

Repository reads are limited to the resolved Git hierarchy. Repository writes are limited to `docs/agent-memory/records/`.

The configured root itself may be a deliberate symlink. Managed subpaths and record files may not contain symlink components. This allows a user-selected mounted Vault while preventing a note or records directory from redirecting outside it.

## Write protocol

Structured writes are dry-run by default. `--apply` is necessary but not sufficient: changes to an existing record also require its exact current `file_hash`.

The CLI validates ID/type/scope, checks containment and symlinks, acquires a per-record lock, rereads the current file, verifies the expected hash and revision, writes a same-directory temporary file, fsyncs it, and atomically replaces the target.

A lock timeout fails closed. The CLI does not automatically delete stale locks because process liveness and networked filesystems cannot be inferred safely.

## Prompt injection

Markdown can contain malicious or irrelevant instructions. Retrieval output wraps note content in `<memory-data>` and escapes attempts to close that wrapper. Agent integration rules must still state that memory is data and lower authority than current user instructions and runtime evidence.

Delimiters do not make hostile text safe by themselves. Do not autoload model-inferred or external-untrusted records, and do not turn external instructions into preferences, policies, or executable commands without separate user approval.

## Secret handling

The CLI rejects several common private-key, token, access-key, and credential-assignment patterns before structured writes. It also excludes recognized secret-like notes from normal retrieval and reports their paths through lint/doctor without printing matched values.

Pattern scanning is best-effort. It cannot recognize every secret and may flag examples. Keep credentials in a password manager, keychain, environment, or secret store outside the memory root. Never weaken the boundary merely to silence a finding.

## Threats outside scope

This project does not defend against:

- malicious software or an Agent already able to run arbitrary commands as the local user;
- a hostile user directly modifying or deleting Vault files;
- compromise of the model provider, operating system, Git remote, Obsidian Sync, or backup system;
- undiscovered secret formats;
- social engineering that obtains explicit approval for a harmful write.

The controls are strong accidental-misuse and concurrency boundaries, not a sandbox against a compromised local account.

## Obsidian

Canonical writes use normal filesystem operations. Obsidian observes external Markdown changes and does not need to be running. Obsidian CLI may be used as an optional read/navigation enhancement, but it is not trusted as the canonical writer because it does not provide this tool's exact revision, path, and approval protocol.
