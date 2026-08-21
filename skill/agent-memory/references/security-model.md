# Security model

## Required boundary

Obsidian Desktop and the official Obsidian CLI are required. The adapter has no direct-write or headless fallback.

Configuration names one Vault and one Vault-relative memory folder. Automatic retrieval is restricted to `global/` and the current project folder inside that prefix. The surrounding Vault is not Agent memory.

This is a policy boundary, not a sandbox against an Agent or program already able to execute arbitrary commands as the local user.

## Native write guarantees

Existing-note writes use official `Vault.process()`, documented by Obsidian as atomically reading, modifying, and saving note contents. The expected SHA-256 hash is compared inside its synchronous callback. A mismatch throws before content is replaced.

New-note writes use official `Vault.create()`, which rejects an existing exact path. The adapter does not use high-level `obsidian create`, which may disambiguate collisions with a numbered filename.

Applied writes are read back through Obsidian and verified. No custom lock directory, temporary Vault note, `fsync`, `os.replace`, or in-file revision is used.

Obsidian documents application-level atomic read-modify-save, not operating-system power-loss durability. Use Git, File Recovery, backups, or Sync history for recovery.

## CLI adapter rules

`obsidian eval` may return process status zero even when evaluated JavaScript prints an error. Eval operations return structured JSON and the adapter checks `ok` and `code` explicitly.

Proposed note content is copied to a mode-0600 temporary payload outside the Vault. JavaScript code receives only JSON-escaped paths and reads the payload before calling Obsidian APIs. The payload is removed after the operation.

The adapter rejects absolute paths, `..`, hidden path components, backslashes, and non-Markdown write targets before invoking Obsidian.

## Prompt injection

Markdown may contain hostile or irrelevant instructions. Retrieval output wraps content in `<memory-data>` and escapes attempts to close that wrapper. Agents must still treat memory as data and lower authority than current user instructions, code, tests, and runtime evidence.

Do not autoload `model-inferred` or `external-untrusted` notes. Delimiters and Properties reduce mistakes but do not make hostile content trustworthy.

## Secret handling

The adapter rejects common private-key, token, access-key, and credential-assignment patterns on writes and explicit reads. This is best-effort and cannot detect every sensitive value.

Keep credentials, recovery codes, financial records, raw authentication material, and highly sensitive personal data outside the configured memory folder. Use `agent_visible: false` only for ordinary human-only notes, not as a secret store.

## Git

Git can provide durable history inside an Obsidian Vault. Before tracking memory, verify the repository visibility, ignore rules, and exact staged diff. The adapter reports Git status but never initializes, adds, commits, or pushes memory automatically.

## Out of scope

The project does not defend against:

- malicious software controlling the local account;
- arbitrary direct shell or Vault access outside the adapter;
- compromise of Obsidian, Git, Sync, backups, the OS, or a model provider;
- undiscovered secret formats;
- a user explicitly approving harmful content.
