# Obsidian memory protocol

## Canonical layout

```text
<configured Vault>/<memory_folder>/
├── Home.md
├── Memory.base
├── global/
├── projects/<stable-project-id>/
├── inbox/
└── archive/
```

- `global/`: explicit cross-project preferences, environment facts, and stable conventions.
- `projects/`: project-specific active memory selected from the current checkout identity.
- `inbox/`: inferred global preferences, external material, and low-confidence candidates; never autoloaded.
- `archive/`: retired notes excluded from normal retrieval.

There are no per-Agent directories. Every compatible Agent uses the same folder and protocol.

Configure a Vault name and Vault-relative folder:

```json
{
  "vault": "My Vault",
  "memory_folder": "Agent Memory"
}
```

The adapter obtains the absolute Vault path from `obsidian vault info=path`. Public configuration never hardcodes a user's home path.

## Ordinary Obsidian notes

Every memory is ordinary Markdown. Recommended Properties:

```yaml
---
title: Public API compatibility
type: constraint
state: active
authority: normative
trust: user-confirmed
source: current-user-instruction
autoload: true
agent_visible: true
sensitivity: normal
project: github.com/example/project
created: 2026-08-21T10:00:00Z
updated: 2026-08-21T10:00:00Z
review_after: 2026-11-21
---
```

Obsidian owns YAML parsing and typed Properties. Ordinary human-authored notes may use additional Properties.

Recommended `type` values:

- `decision`
- `constraint`
- `pitfall`
- `preference`
- `environment`
- `runbook`
- `fact`
- `reference`

Recommended `state` values:

- `active`
- `candidate`
- `disputed`
- `superseded`
- `archived`

Authority values:

- `descriptive`: what the project currently does; current verified evidence wins.
- `normative`: what the project should do; implementation conflict is drift, not permission to overwrite the requirement.

Trust values:

- `user-confirmed`
- `runtime-verified`
- `repo-derived`
- `model-inferred`
- `external-untrusted`

`model-inferred` and `external-untrusted` notes never autoload, even when `autoload: true` is present.

## Automatically managed notes

Memory Closeout emits a constrained canonical form and adds:

```yaml
schema_version: 1
managed_by: agent-memory
evidence_paths:
  - src/auth/session.ts
  - tests/auth/session.test.ts
evidence_fingerprint: sha256:...
verified_by:
  - pnpm test auth
verified_at: 2026-08-21T10:30:00Z
```

Only these notes may be updated automatically. Closeout rejects an existing target without `managed_by: agent-memory`.

Managed schema rules:

- Missing `schema_version` on an exact managed note means legacy schema 0.
- `schema_version: 1` is current.
- Malformed or future versions fail closed.
- Ordinary notes have no required schema and are never adopted automatically.

Preview and apply the constrained v0-to-v1 migration with `agent-memory migrate`. It inserts one fixed schema line after the existing frontmatter opener, preserves every other byte, and uses expected-hash `Vault.process()` semantics. It is not a general YAML migration engine.

Evidence rules:

- Paths are exact Git-root-relative POSIX file paths.
- Directories, globs, absolute paths, `..`, backslashes, symlinks, missing files, and out-of-root targets are rejected.
- At most 32 files are allowed.
- Each file is limited to 2 MB and the combined set to 8 MB.
- The fingerprint hashes sorted path names and file bytes without printing file contents.
- `runtime-verified` requires at least one `verified_by` entry.
- Active descriptive project notes require evidence.
- Normative notes may omit code evidence when the requirement itself is the durable authority.

The automatic renderer uses fixed keys and JSON-compatible YAML values. This is not a general YAML parser. Applied Properties are read back through Obsidian Metadata Cache.

## Freshness

For an automatically managed current-project note, the adapter recomputes the evidence fingerprint during retrieval.

| Result | Meaning | Context behavior |
|---|---|---|
| `fresh` | Descriptive evidence matches | Include |
| `needs-review` | Descriptive evidence changed, is missing, or is invalid | Exclude content and emit warning |
| `aligned` | Normative evidence matches | Include |
| `review-required` | Normative evidence changed | Include requirement and warn |
| `drift` | Drift is already recorded | Include requirement and warn |
| `normative` | Normative note has no evidence binding | Include according to trust |
| `untracked` | Ordinary or legacy note | Preserve existing trust/autoload behavior |

A changed fingerprint is only a relevance signal. The active Agent performs semantic comparison. For descriptive memory it refreshes the fact from current evidence. For normative memory it checks whether the implementation remains aligned; it never rewrites the requirement merely to match code.

Targeted search can return a stale note but labels its freshness. Bootstrap context does not include stale descriptive content.

## Memory Closeout manifest

A manifest is a JSON object containing a `changes` array:

```json
{
  "schema_version": 1,
  "changes": [
    {
      "target": "project",
      "path": "architecture/authentication.md",
      "title": "Authentication architecture",
      "type": "fact",
      "authority": "descriptive",
      "trust": "runtime-verified",
      "source": "tests",
      "state": "active",
      "autoload": true,
      "evidence_paths": [
        "src/auth/session.ts",
        "tests/auth/session.test.ts"
      ],
      "verified_by": ["pnpm test auth"],
      "body": "Authentication currently uses rotating server-side sessions."
    }
  ]
}
```

Required change fields:

- `target`: `project` or `inbox`.
- `path`: stable destination path relative to that lane, ending in `.md`.
- `title`, `type`, `authority`, `trust`, `source`, and non-empty Markdown `body`.
- `autoload`: boolean.
- `evidence_paths`: array, empty only when lane policy permits it.
- `verified_by`: array.

Allowed automatic sources:

- `code`
- `tests`
- `runtime`
- `current-user-instruction`
- `agent-inference`
- `external`

### Project lane

The final path is:

```text
projects/<current-project-id>/<path>
```

Rules:

- A Git root is required.
- Active descriptive notes require `repo-derived` or `runtime-verified` trust and non-empty evidence.
- Normative notes require `user-confirmed` trust and `source: current-user-instruction`.
- `model-inferred` and `external-untrusted` content is rejected and must be routed to inbox.
- `state` may be `active` or `superseded`; superseded notes cannot autoload.

### Inbox lane

The final path is:

```text
inbox/<current-project-id>/<path>
```

Inbox notes are forced to:

```yaml
state: candidate
autoload: false
```

Use `intended_scope: global` for an inferred global preference and `intended_scope: project` for an uncertain project conclusion.

### Explicit no-memory result

If closeout finds no durable knowledge, use:

```json
{
  "schema_version": 1,
  "changes": [],
  "no_memory_reason": "Only formatting and generated files changed."
}
```

An empty manifest without a reason is invalid. The reason is reported but is not stored as a memory note. During the v0.4 transition, a missing manifest version is accepted as legacy schema 0 with a warning; all current examples and generated notes use schema 1. Future manifest versions are rejected.

## Closeout workflow

Audit first:

```bash
agent-memory closeout --cwd /path/to/project
```

Preview a manifest:

```bash
agent-memory closeout \
  --cwd /path/to/project \
  --manifest /tmp/memory-closeout.json
```

Apply policy-compliant automatic writes:

```bash
agent-memory closeout \
  --cwd /path/to/project \
  --manifest /tmp/memory-closeout.json \
  --apply
```

All manifest entries are validated before the first write. Duplicate targets fail before mutation. Each note then uses independent `Vault.create()` or `Vault.process()` CAS semantics. If a later note fails, the command reports the already applied counts and the failed target.

Running the same unchanged closeout again preserves timestamps and reports the note as skipped rather than rewriting it.

## Machine-readable protocol

Every `agent-memory` subcommand supports `--json`. Protocol v1 emits one envelope containing `protocol_version`, `ok`, a stable `code`, `command`, structured `data`, and `warnings`. Failure envelopes add `message` and `recoverable`; they never mix human output into stdout.

Runtime integrations should consume the envelope and preserve exit-status semantics instead of parsing human text.

## Retrieval

Use native Search operators and Properties:

```bash
obsidian vault="My Vault" search \
  query='[autoload:true] -[trust:model-inferred] -[agent_visible:false]' \
  path="Agent Memory/global" \
  format=json
```

Use `search:context` for matching lines and `Memory.base` for a human-readable or JSON index. The adapter limits retrieval to `global/` and the current `projects/<id>/` folder, then applies freshness checks to managed project notes.

## Explicit writes

A generic write replaces one complete note. Use it for direct user requests, global memory, and ordinary notes. Do not split one logical update across `property:set`, `append`, and other independent commands.

For existing notes, the adapter calls `Vault.process()` with an expected hash. For new notes, it calls `Vault.create()`. Obsidian Metadata Cache and Properties replace custom YAML parsing.

Human edits in Obsidian are normal. There is no `reconcile` step and no embedded revision field.

## History

Do not append duplicate History sections inside notes. Use:

- File Recovery for short-term local recovery;
- Sync history when available;
- Git for durable diff, attribution, and rollback.

The adapter never initializes, stages, commits, or pushes the memory folder automatically.

## Bases

`Memory.base` indexes active notes under `global/` and `projects/`, with an additional Autoload view. It displays schema, authority, trust, management, and verification fields. Customize views in Obsidian rather than generating a second index database.
