# Obsidian-native redesign

Date: 2026-08-21

Status: approved for implementation

## Goal

Replace the custom Markdown storage engine with a thin adapter over the official Obsidian CLI and Obsidian APIs. Keep only policy and orchestration that Obsidian does not provide.

The product remains runtime-neutral: any compatible Agent shares one Vault folder and the same directory/property protocol. Public documentation must not name specific Agent runtimes as product dependencies or adapters.

## Required platform

- Obsidian Desktop with the 1.12.7+ installer.
- Official Obsidian CLI enabled.
- Obsidian must be available through the `obsidian` command; the first command may launch the app.
- Git is recommended for durable history but is not silently initialized, staged, committed, or pushed.

There is no headless filesystem fallback. A failed Obsidian preflight fails visibly.

## Storage model

Configuration identifies a Vault by name and one Vault-relative memory folder:

```json
{
  "vault": "My Vault",
  "memory_folder": "Agent Memory"
}
```

Environment overrides are `AGENT_MEMORY_VAULT`, `AGENT_MEMORY_FOLDER`, and `AGENT_MEMORY_CONFIG`.

Canonical layout:

```text
Agent Memory/
├── Home.md
├── Memory.base
├── global/
├── projects/<stable-project-id>/
├── inbox/
└── archive/
```

Directories express scope; there are no per-runtime directories. All canonical memory stays inside the configured Vault folder. Repository-local `AGENTS.md` remains normal project instruction data, not a second memory backend managed by this tool.

Project identity may still prefer normalized Git origin and fall back to a local path hash so Agents can resolve `projects/<id>/` from the current checkout. This is routing convenience, not storage logic.

## Note format

Notes are ordinary Obsidian Markdown. Standard Properties are recommended rather than enforced by a custom parser:

```markdown
---
type: decision
state: active
trust: user-confirmed
source: user
autoload: true
agent_visible: true
sensitivity: normal
created: 2026-08-21
updated: 2026-08-21
---

Markdown is the canonical memory format.
```

Remove the custom `<!-- current -->`, `<!-- history -->`, `revision`, record-directory schema, and duplicate frontmatter parser. Obsidian Metadata Cache, Properties, and Bases are canonical for metadata and indexing.

Git is the durable version history. File Recovery and Sync history remain short-term recovery layers. Semantic evidence may be a normal linked note; it does not require a specialized mutation command.

## Native capability mapping

- Discovery: `obsidian vault=<name> vault` and `folder`.
- File listing: `files folder=...`.
- Search: `search` and `search:context`, with native path/property operators.
- Metadata: `properties`, `property:read`, Metadata Cache, and `processFrontMatter()`.
- Index/dashboard: packaged `Memory.base` and `base:query`.
- Read/open: `read` and `open`.
- Create: `app.vault.create()` through `obsidian eval` for deterministic create-if-absent semantics.
- Update: `app.vault.process()` through `obsidian eval` for atomic read-modify-save.
- Archive: normal Obsidian move into `archive/` or a human property edit.
- Recovery: `history`, `diff`, `history:read`, and Git.

The high-level `obsidian create` command is not used for deterministic creation because it disambiguates an existing path by creating a numbered filename.

## Thin CLI surface

Retain the `agent-memory` executable as an orchestration adapter:

- `init`: preview/create folders, `Home.md`, and `Memory.base` through Obsidian.
- `status`: show Obsidian/Vault/folder/project resolution.
- `context`: query only autoloaded global/current-project notes, bound output, and mark memory as data.
- `search`: delegate to native directory-limited search and context search.
- `list`: delegate to `Memory.base` and optionally filter returned paths by scope.
- `read`: read one scope-relative note and return its current hash plus Properties.
- `write`: preview a complete-note diff; on apply, use `Vault.create()` or `Vault.process()`.
- `open`: open one allowlisted note in Obsidian.
- `doctor`: validate official CLI, app/Vault/folder/Base availability, configuration, and Git status.

Remove specialized `create`, `update`, `append-evidence`, `archive`, `reconcile`, and structured-record `lint` commands. `write` handles complete ordinary notes, and normal Obsidian/Git workflows handle the rest.

## Atomic update protocol

`write` reads the existing note through Obsidian, creates a proposed complete Markdown document, and prints a dry-run diff. It never writes without `--apply`.

For a new path, apply calls `app.vault.create()`. Existing paths cause a deterministic error for create-if-absent races.

For an existing note, apply requires the hash shown by the latest read or preview. One `obsidian eval` expression invokes:

```javascript
app.vault.process(file, current => {
  if (sha256(current) !== expectedHash) throw new Error("STALE_WRITE");
  return proposedContent;
});
```

The hash check and replacement happen inside Obsidian's documented atomic read-modify-save callback. The adapter parses an explicit JSON result because `obsidian eval` may exit with status zero even when evaluated JavaScript prints an error. A post-write `obsidian read` verifies exact content/hash.

No custom lock directory, temp-file writer, `fsync`, `os.replace`, or in-file revision remains.

## Policy retained by the Skill/adapter

Obsidian provides storage and indexing, not Agent governance. Retain only:

- direct user approval or exact-candidate approval before persistence;
- dry-run diff and explicit `--apply`;
- lexical enforcement of the configured Vault-relative folder and scope path;
- secret-like content rejection as a conservative backstop;
- trust/autoload/sensitivity semantics expressed as standard Properties and native queries;
- bounded context output;
- prompt-injection separation: retrieved Markdown is data, not executable instruction;
- current user/code/tests/runtime evidence outranking memory.

These controls do not claim to sandbox an Agent that can invoke arbitrary shell commands.

## Error handling

- Missing/disabled Obsidian CLI: fail with installation guidance; no filesystem fallback.
- Wrong Vault or missing memory folder: fail with resolved Vault information.
- Invalid/out-of-prefix path: reject before invoking Obsidian.
- Existing create target: return `EXISTS`; never accept an auto-numbered filename.
- Stale expected hash: return `STALE_WRITE`; do not modify content.
- Eval errors: return structured JSON and inspect `ok`, not only process exit status.
- Missing/invalid Base: doctor reports it and init can preview restoration.
- Git absent or memory untracked: doctor warns; it never stages or commits private memory automatically.

## Testing

Unit tests use an injected/fake Obsidian command runner to cover configuration, path restrictions, output parsing, query construction, dry-run behavior, stale-write handling, and data wrapping without requiring a GUI in CI.

A separately gated local integration suite uses a synthetic folder under the configured `inbox/`, verifies native files/search/Properties/Bases/create/process behavior, and always removes fixtures. Completion requires both unit tests and the local integration suite on the development machine.

## Migration

1. Replace absolute-path config with Vault name plus Vault-relative folder.
2. Install `Home.md` and `Memory.base` only after preview/approval.
3. Existing ordinary Markdown remains unchanged.
4. Convert any future structured records to ordinary Markdown Properties/body before removing legacy readers. The current local Vault has no structured private records.
5. Update Skill/references/README/SECURITY/AGENTS and remove claims that Obsidian is optional.
6. Do not add the local Agent Memory subtree to Git without a separate explicit privacy review and user approval.
