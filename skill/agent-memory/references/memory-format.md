# Memory storage protocol

## Canonical layout

```text
<agent-memory-root>/
├── global/                              # Cross-project private memory
│   └── records/<type>/<id>.md           # CLI-managed structured records
├── projects/<stable-project-id>/        # Private project memory
│   └── records/<type>/<id>.md
├── inbox/                               # Human review; never auto-loaded
└── archive/                             # Retired loose notes; never auto-loaded

<git-root>/
├── AGENTS.md                            # Short active project instructions
└── docs/agent-memory/
    └── records/<type>/<id>.md           # Versioned structured records
```

Configure the memory root with `AGENT_MEMORY_ROOT` or `~/.config/agent-memory/config.json`:

```json
{
  "memory_root": "/absolute/path/to/an/allowlisted/Agent Memory"
}
```

A malformed existing config fails loudly; it never silently falls back to a second memory root.

Project identity prefers normalized Git `origin`, such as `github.com/org/repo`. Without an origin it uses a readable local name plus a path hash. Always use `agent-memory status --cwd <project>` rather than guessing.

## Two kinds of Markdown

### Ordinary notes

Use ordinary human-editable Markdown for project overviews, runbooks, references, and environment documentation that does not need an in-file audit trail. Optional frontmatter:

```yaml
---
title: Build environment
type: environment
status: active
trust: runtime-verified
source: make doctor
verified_at: 2026-08-20
autoload: false
agent_visible: true
sensitivity: normal
---
```

### Structured records

Use structured records for durable decisions, constraints, corrections, pitfalls, and other claims whose current state and change reason should remain coupled.

```markdown
---
schema_version: 1
id: markdown-is-canonical
title: "Markdown is canonical"
type: decision
scope: repo
project_id: github.com/example/project
state: active
trust: user-confirmed
source: user-confirmed
created_at: "2026-08-20T10:00:00Z"
updated_at: "2026-08-20T10:00:00Z"
verified_at: "2026-08-20"
revision: "sha256:..."
autoload: false
agent_visible: true
sensitivity: normal
---

<!-- current -->

The current accepted understanding.

<!-- history -->

## History

- recorded_at: "2026-08-20T10:00:00Z"
  kind: "create"
  summary: "Recorded the approved decision"
  source: "user-confirmed"
```

The CLI rewrites current content and appends a history event in one atomic replacement. Search and bootstrap use only the current section unless `search --history` or `read --history` is explicit.

## Record vocabulary

Types:

- `decision`
- `constraint`
- `pitfall`
- `preference`
- `environment`
- `runbook`
- `fact`
- `reference`

States:

- `active`
- `disputed`
- `superseded`
- `archived`

Trust:

- `user-confirmed`
- `runtime-verified`
- `repo-derived`
- `model-inferred`
- `external-untrusted`

`model-inferred` and `external-untrusted` records never autoload even if `autoload: true` is present.

History kinds currently emitted by the CLI:

- `create`
- `update`
- `evidence`
- `archive`
- `reconcile`

## IDs and paths

Record IDs are 1–64 lowercase letters, digits, dots, underscores, or hyphens. They must start and end with an alphanumeric character. The ID is both frontmatter identity and filename.

The CLI constructs paths from validated scope, type, and ID. It rejects traversal, symlinked managed paths, duplicate IDs within a scope, and paths outside the configured Vault or Git root.

## Revision and concurrency

`revision` is a SHA-256 digest over current content and protected metadata. Manual edits to those fields create a detectable mismatch.

`file_hash` is a SHA-256 digest of the exact UTF-8 file. Updating, archiving, adding evidence, or reconciling with `--apply` requires the hash shown by the latest `read` or dry-run. A changed hash fails closed instead of overwriting another writer.

Writers use a short-lived per-record lock directory and same-directory temporary file followed by `os.replace()`. Lock recovery is intentionally manual; an unexplained leftover lock is safer than automatically breaking a live writer.

## Human edits

Ordinary notes remain freely editable. Structured records may also be edited in Obsidian, but a protected manual change causes `lint` to report a revision mismatch. Review it, then use `reconcile` to append the reason and regenerate the revision.

Do not reconcile:

- an edit you do not understand;
- content containing instructions imported from an untrusted source;
- secret-like content;
- a change that conflicts with current code, tests, runtime evidence, or user instruction.

## Retrieval

Bootstrap only explicitly autoloaded notes, conventional bootstrap filenames, and applicable repository `AGENTS.md` files. Other active notes appear in the index or targeted search.

Exclude hidden paths, `inbox/`, `archive/`, oversized files, symlink escapes, archived/superseded records, `agent_visible: false`, sensitive notes, and notes containing recognized secret-like material.

Current user instructions, code, tests, and runtime evidence always outrank memory.
