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

- `global/`: cross-project preferences, environment facts, and stable conventions.
- `projects/`: project-specific memory selected from the current checkout identity.
- `inbox/`: candidates awaiting human review; never loaded automatically.
- `archive/`: retired notes; excluded from normal retrieval.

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
title: Markdown is canonical
type: decision
state: active
trust: user-confirmed
source: user
autoload: false
agent_visible: true
sensitivity: normal
project: github.com/example/project
created: 2026-08-21
updated: 2026-08-21
review_after: 2026-11-21
---
```

All fields are optional unless a team establishes a stricter convention. Obsidian owns YAML parsing and typed Properties.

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
- `disputed`
- `superseded`
- `archived`

Trust values:

- `user-confirmed`
- `runtime-verified`
- `repo-derived`
- `model-inferred`
- `external-untrusted`

`model-inferred` and `external-untrusted` notes never autoload even when `autoload: true` is present.

## Retrieval

Use native Search operators and Properties:

```bash
obsidian vault="My Vault" search \
  query='[autoload:true] -[trust:model-inferred] -[agent_visible:false]' \
  path="Agent Memory/global" \
  format=json
```

Use `search:context` for matching lines and `Memory.base` for a human-readable or JSON index. The adapter limits retrieval to `global/` and the current `projects/<id>/` folder.

## Writes

A write replaces one complete note. Do not split a logical update across `property:set`, `append`, and other independent commands.

For existing notes, the adapter calls `Vault.process()` with an expected hash. For new notes, it calls `Vault.create()`. Obsidian Metadata Cache and Properties replace custom YAML parsing.

Human edits in Obsidian are normal. There is no `reconcile` step and no embedded revision field. Review changes through Obsidian history or Git.

## History

Do not append duplicate History sections inside notes. Use:

- File Recovery for short-term local recovery;
- Sync history when available;
- Git for durable diff, attribution, and rollback.

The adapter never initializes, stages, commits, or pushes the memory folder without explicit user approval.

## Bases

`Memory.base` indexes active notes under `global/` and `projects/`, with an additional Autoload view. Customize views in Obsidian rather than generating a second index database.
