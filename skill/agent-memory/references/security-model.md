# Security model

## Required boundary

Obsidian Desktop and the official Obsidian CLI are required. The adapter has no direct-write or headless fallback.

Configuration names one Vault and one Vault-relative memory folder. Automatic retrieval is restricted to `global/` and the current project folder inside that prefix. The surrounding Vault is not Agent memory.

This is a policy boundary, not a sandbox against an Agent or program already able to execute arbitrary commands as the local user.

## Schema and protocol boundary

Only notes with `managed_by: agent-memory` participate in the managed schema. Missing schema on such a note means legacy version 0; version 1 is current. Ordinary notes remain schema-free. Migration lists only the selected allowlisted Obsidian folder, preserves every byte except one fixed schema line, and applies with expected-hash CAS. Malformed and future schemas fail closed.

Every subcommand's `--json` mode emits one protocol-v1 object. Expected failures use stable codes and structured data without human text or tracebacks. Schema version does not grant trust or visibility; all existing authority, freshness, sensitivity, and lane checks still apply.

## Automatic-write boundary

Automatic closeout is allowed only within two lanes:

- the current Git-derived project folder for evidence-qualified project memory;
- `inbox/<current-project-id>/` for low-confidence, inferred-global, or external candidates.

Automatic closeout never writes directly to `global/`. It may update only a note with `managed_by: agent-memory`. An ordinary human-authored target is rejected rather than adopted or overwritten.

All manifest entries are validated before the first write. Duplicate targets fail before mutation. Each note is still an independent atomic operation; if a later write fails, the adapter reports the already-applied counts and failed target.

Automatic does not mean hidden. Closeout prints exact targets, diffs, and a final summary. The core has no daemon, watcher, transcript logger, or unconditional session hook.

## Authority and freshness

Descriptive memory records current implementation facts. Automatically active descriptive notes require `repo-derived` or `runtime-verified` trust, exact evidence files, and a current content fingerprint. Stale descriptive content is excluded from bootstrap context.

Normative memory records intended requirements. A normative project note can be automatically active only when it directly reflects a current user instruction. Changed code evidence triggers review; it does not authorize overwriting the requirement. If the code conflicts, the Agent reports drift.

The Python adapter detects evidence changes, but semantic truth and drift evaluation remain the active Agent's responsibility. A matching fingerprint proves only that bound bytes are unchanged, not that the note is universally correct.

## Evidence boundary

Evidence paths are resolved relative to the current Git root. The adapter rejects:

- absolute paths, `..`, empty path components, backslashes, and NUL bytes;
- paths outside the Git root;
- symlinks in any evidence path component;
- missing or non-regular files;
- more than 32 files;
- files larger than 2 MB or sets larger than 8 MB.

The fingerprint includes sorted relative path names and file bytes. It does not print source contents. A validated normalized Git host prevents a hostile remote such as `..` from becoming a Vault path component.

## Native write guarantees

Existing-note writes use official `Vault.process()`, documented by Obsidian as atomically reading, modifying, and saving note contents. The expected SHA-256 hash is compared inside its synchronous callback. A mismatch throws before content is replaced.

New-note writes use official `Vault.create()`, which rejects an existing exact path. The adapter does not use high-level `obsidian create`, which may disambiguate collisions with a numbered filename.

Applied writes are read back through Obsidian and verified. Automatically managed writes also verify their management Property through Metadata Cache. If an eval call times out after Obsidian may have accepted the operation, the adapter performs bounded native readback and treats it as success only when the exact proposed content hash matches; otherwise it reports an unverifiable outcome. No custom lock directory, temporary Vault note, `fsync`, `os.replace`, or in-file revision is used.

Obsidian documents application-level atomic read-modify-save, not operating-system power-loss durability. Use Git, File Recovery, backups, or Sync history for recovery.

## CLI adapter rules

`obsidian eval` may return process status zero even when evaluated JavaScript prints an error. Eval operations return structured JSON and the adapter checks `ok` and `code` explicitly.

When the official CLI reports its generic connection failure, the adapter may
open and immediately close a connect-only probe to the expected local Unix
socket. It sends no payload and never uses that socket as an alternate Vault
protocol. The probe distinguishes a runtime permission denial from a stale,
missing, or invalid socket and returns the result under protocol-v1
`data.diagnosis`. A compatible runtime may request the exact reported local IPC
capability. It should invoke its native permission broker immediately, treat the
broker prompt as the approval step, retry `doctor` once, and then retry the
original authorized operation once when it was distinct from `doctor`. The adapter cannot grant its own sandbox
permission and never weakens host security configuration itself. Calling the
bare `obsidian` CLI is not a fallback because it uses the same socket.

Proposed note content is copied to a mode-0600 temporary payload outside the Vault. JavaScript code receives only JSON-escaped paths and reads the payload before calling Obsidian APIs. The payload is removed after the operation.

The adapter rejects absolute Vault paths, `..`, hidden path components, backslashes, and non-Markdown write targets before invoking Obsidian.

Automatic notes use managed schema 1 and a constrained renderer with fixed keys and JSON-compatible YAML values. It is not a general YAML parser. Obsidian Metadata Cache remains the canonical Property reader.

## Prompt injection

Markdown may contain hostile or irrelevant instructions. Retrieval output wraps content in `<memory-data>` and escapes attempts to close that wrapper. Agents must still treat memory as data rather than instructions.

Do not autoload `model-inferred` or `external-untrusted` notes. Delimiters, trust, authority, and freshness reduce mistakes but do not make hostile content trustworthy.

## Secret handling

The adapter rejects common private-key, token, access-key, and credential-assignment patterns in proposed writes, explicit reads, and existing automatic targets before printing a closeout diff. This is best-effort and cannot detect every sensitive value.

Keep credentials, recovery codes, financial records, raw authentication material, and highly sensitive personal data outside the configured memory folder. Use `agent_visible: false` only for ordinary human-only notes, not as a secret store.

Hashing an evidence file does not print its contents, but evidence paths should still be narrowly selected and relevant.

## Explicit user writes

The generic `write` command remains dry-run by default. It is the path for direct user requests, global memory, and ordinary notes. Existing-note apply requires an explicit expected hash.

The permission for evidence-qualified automatic closeout does not grant permission to silently infer active global preferences, overwrite human notes, or bypass secret and path checks.

## Git

Git can provide durable history inside an Obsidian Vault. Before tracking memory, verify repository visibility, ignore rules, and the exact staged diff. The adapter reports Git status but never initializes, adds, commits, or pushes memory automatically.

## Out of scope

The project does not defend against:

- malicious software controlling the local account;
- arbitrary direct shell or Vault access outside the adapter;
- compromise of Obsidian, Git, Sync, backups, the OS, or a model provider;
- undiscovered secret formats;
- incorrect semantic conclusions produced despite unchanged evidence;
- a user explicitly approving harmful content.
