# Obsidian Agent Memory

**English** | [简体中文](README.zh-CN.md)

Obsidian-native, evidence-driven Markdown memory for any compatible AI agent, powered by the official Obsidian CLI.

> Alpha Preview. Core workflows are implemented, but schema, compatibility, field-quality, and recovery evidence are still being hardened before Beta.

## What it does

Obsidian Agent Memory gives compatible agents one shared, human-readable memory folder inside an Obsidian Vault.

- **Obsidian-native** — official Search, Properties, Bases, File Recovery, and UI.
- **Runtime-neutral** — no per-runtime memory directories, hooks, or adapters.
- **Evidence-driven** — verified project facts bind to exact repository files and a content fingerprint.
- **Versioned** — managed notes and Closeout manifests use schema version 1, with safe preview-first migration from v0.3 notes.
- **Machine-readable** — every command supports one protocol-v1 `--json` envelope and stable error codes.
- **Measurable** — a scenario corpus scores capture, routing, authority, no-memory decisions, and unsafe active writes.
- **Freshness-aware** — changed evidence prevents stale descriptive facts from autoloading.
- **Intent-preserving** — normative requirements report implementation drift instead of being rewritten to match code.
- **Automatic closeout** — non-trivial verified work updates durable project knowledge without waiting for a separate “remember this” request.
- **Human-visible** — automatic targets, diffs, and result counts remain visible; ordinary notes stay editable in Obsidian.
- **Atomic per note** — existing notes use Obsidian's documented `Vault.process()` read-modify-save API.
- **Git-friendly** — use Git for durable history without embedding duplicate History sections.

## Requirements

- Obsidian Desktop installed with the 1.12.7+ installer.
- Official Obsidian CLI enabled under **Settings → General → Command line interface**.
- Python 3.10+ for the thin policy adapter.
- Git for evidence-qualified automatic project memory.
- Git is optional for manual/global memory, but recommended for durable memory history.
- Sandboxed Agent runtimes must support user-approved connect access to the
  official Obsidian CLI's exact local IPC socket.

There is no direct-filesystem or headless fallback. If Obsidian CLI is unavailable, memory operations fail visibly.

## Architecture

```text
compatible agents
       │
       ├── Agent Skill policy
       │     ├── context at task start
       │     └── Memory Closeout before completion
       │
       └── thin agent-memory adapter
                  │
          official Obsidian CLI
                  │
       Search / Properties / Bases
       Vault.create / Vault.process
                  │
        one allowlisted Vault folder
                  │
             Obsidian UI
                  │
          Git (optional history)
```

The Agent performs semantic comparison. The adapter performs deterministic path, evidence, policy, diff, CAS, and secret checks. Obsidian owns canonical storage, metadata parsing, search, indexes, and UI.

The adapter does not crawl the Vault, maintain a database, create lock directories, implement a filesystem writer, or run a background daemon.

## Install

```bash
git clone https://github.com/longbow1998/obsidian-agent-memory.git
cd obsidian-agent-memory

mkdir -p "$HOME/.agents/skills" "$HOME/.local/bin"
ln -s "$PWD/skill/agent-memory" "$HOME/.agents/skills/agent-memory"
ln -s "$PWD/skill/agent-memory/scripts/agent_memory.py" \
  "$HOME/.local/bin/agent-memory"
```

Link the same Skill directory into any additional Skills locations required by your runtime. Do not copy it into separate variants.

Verify the official CLI:

```bash
obsidian version
obsidian vaults verbose
```

## Configure

```bash
mkdir -p "$HOME/.config/agent-memory"
cp skill/agent-memory/assets/config.example.json \
  "$HOME/.config/agent-memory/config.json"
```

Edit the Vault name and Vault-relative folder:

```json
{
  "vault": "My Vault",
  "memory_folder": "Agent Memory"
}
```

Environment overrides:

```text
AGENT_MEMORY_CONFIG
AGENT_MEMORY_VAULT
AGENT_MEMORY_FOLDER
```

Initialize through Obsidian. The first command only previews targets:

```bash
agent-memory init
agent-memory init --apply
agent-memory doctor --cwd /path/to/project
```

Initialization creates missing folders, `Home.md`, and `Memory.base`; it never overwrites existing files.

## Sandboxed runtime compatibility

The official Obsidian CLI connects to the running desktop app through local
IPC. A host sandbox can block that connection and the CLI then reports the
misleading message "The CLI is unable to find Obsidian" even while the app is
running. This affects the bare `obsidian` command and the `agent-memory`
adapter equally; the adapter does not create a second connection path.

If a compatible runtime is known to block local IPC by default, invoke its
native permission broker before the first `agent-memory` command and run later
live memory commands through the same authorized path. Keep authorization
scoped to the `agent-memory` command or exact Obsidian Unix-socket capability;
do not deliberately trigger a predictable sandbox failure first.

When the runtime's IPC policy is unknown, run the machine-readable preflight:

```bash
agent-memory doctor --cwd /path/to/project --json
```

When `code` is `OBSIDIAN_ERROR`, inspect `data.diagnosis`:

- `unix_socket_permission_denied` includes the exact
  `required_capability.path`. The compatible Agent should immediately invoke
  the runtime's native permission broker for the narrowest matching Unix-socket
  connect permission. The broker prompt is the approval step; after approval,
  retry `doctor` once and then, when distinct from `doctor`, retry the original
  authorized memory operation once without adding a separate conversational
  confirmation.
- `unix_socket_stale` or `unix_socket_invalid` means Obsidian should be
  restarted once to recreate the socket.
- `unix_socket_missing` or `obsidian_not_running_or_cli_disabled` means the
  desktop app or official CLI is not ready.

The project deliberately does not bypass a host sandbox, edit runtime security
configuration silently, or fall back to direct Vault writes. If a runtime
cannot grant local IPC access, it is incompatible with live Obsidian CLI
operations until its permission policy changes.

Calling bare `obsidian` is not a fallback for a socket permission denial: it
uses the same IPC socket. After scoped permission recovery, creation and updates
must continue through `agent-memory write` or `agent-memory closeout` so path,
expected-hash, sensitivity, and native read-back checks remain active.

## Schema migration

Automatically managed notes use:

```yaml
schema_version: 1
managed_by: agent-memory
```

Ordinary human-authored notes do not require a schema and are never adopted automatically. Notes created by v0.3 have the management marker but no schema version; v0.4 treats them as managed schema 0.

Preview all eligible migrations:

```bash
agent-memory migrate --scope all
```

Apply after reviewing the exact targets:

```bash
agent-memory migrate --scope all --apply
```

Use `--scope project` to limit the operation to the current project. Migration asks Obsidian for Markdown files inside the selected allowlisted folder, selects only managed notes, inserts one fixed schema line, and applies each note with expected-hash `Vault.process()` semantics. It preserves every other byte, skips schema-1 notes, rejects future or malformed schemas, and never changes Git state.

## Directory model

```text
Agent Memory/
├── Home.md
├── Memory.base
├── global/
├── projects/<stable-project-id>/
├── inbox/
└── archive/
```

- `global/` contains explicit cross-project memory.
- `projects/<id>/` contains current-project memory.
- `inbox/` contains inferred global preferences, external material, and low-confidence candidates.
- `archive/` contains retired memory excluded from normal retrieval.

Directories express scope; they are not divided by Agent. The current project ID prefers a validated normalized Git origin and falls back to a local path hash.

## Authority: facts versus intent

### Descriptive memory

`authority: descriptive` says what the project currently does. Examples include the active authentication flow, verified development command, or current integration contract.

High-confidence descriptive project memory may be created and updated automatically. It must use `repo-derived` or `runtime-verified` trust and bind to exact evidence files.

### Normative memory

`authority: normative` says what the project should do. Examples include compatibility requirements, security constraints, or user-confirmed architecture decisions.

A normative project note can enter active memory automatically only when it directly reflects a current explicit user instruction. Inferred normative content goes to `inbox/`. When related code changes, the requirement remains intact and the Agent must check for implementation drift.

## Trust and automatic-write lanes

| Content | Destination | Trust | Behavior |
|---|---|---|---|
| Explicit user-requested memory | Requested global or project note | `user-confirmed` | Controlled write workflow |
| Verified descriptive project fact | Current project folder | `repo-derived` or `runtime-verified` | Automatic closeout |
| Explicit current-user project constraint | Current project folder | `user-confirmed` | Automatic closeout; preserve on code drift |
| Low-confidence project conclusion | `inbox/` | usually `model-inferred` | Candidate, never autoloaded |
| Inferred global preference | `inbox/` | `model-inferred` | Candidate, never autoloaded |
| Unverified external material | `inbox/` | `external-untrusted` | Candidate, never autoloaded |

Automatic closeout never writes directly to `global/` and never overwrites an ordinary human-authored note. It may update only notes marked `managed_by: agent-memory`.

## Read workflow and freshness

```bash
agent-memory context --cwd /path/to/project
agent-memory search "deployment constraint" --scope all --cwd /path/to/project
agent-memory list --scope project --cwd /path/to/project
agent-memory read global/preferences.md
agent-memory open global/preferences.md
```

Search delegates to Obsidian Search and native Properties queries. List delegates to `Memory.base`. Retrieved Markdown is wrapped as data and bounded before being returned to an Agent.

Automatically managed project notes may contain:

```yaml
schema_version: 1
authority: descriptive
managed_by: agent-memory
evidence_paths:
  - src/auth/session.ts
  - tests/auth/session.test.ts
evidence_fingerprint: sha256:...
verified_by:
  - pnpm test auth
verified_at: 2026-08-21T10:30:00Z
```

Freshness is computed from current file contents:

| Status | Meaning | Bootstrap behavior |
|---|---|---|
| `fresh` | Descriptive evidence still matches | Load normally |
| `needs-review` | Descriptive evidence changed, disappeared, or is invalid | Do not autoload the stale content; emit a warning |
| `aligned` | Normative evidence still matches | Load normally |
| `review-required` | Normative evidence changed | Load the requirement with a drift-review warning |
| `drift` | Implementation drift was recorded | Preserve the requirement and warn |
| `normative` | User-confirmed requirement has no code binding | Load according to trust policy |
| `untracked` | Ordinary or legacy note without managed evidence | Preserve the existing trust/autoload behavior |

A fingerprint mismatch means “review required,” not automatically “the note is wrong.” Targeted search can still return stale notes, but labels their freshness.

## Automatic Memory Closeout

Automatic memory is an Agent workflow, not a background watcher. Before completing non-trivial verified work, and at meaningful milestones before likely context loss, the Agent must run:

```bash
agent-memory closeout --cwd /path/to/project
```

This reports repository changes and the freshness of current project memory. The Agent then compares current code, tests, runtime evidence, user instructions, and existing notes.

It should persist only durable knowledge a future Agent would otherwise need to rediscover. It should update stable topic notes rather than create timestamped session logs.

### Closeout manifest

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
      "autoload": true,
      "evidence_paths": [
        "src/auth/session.ts",
        "tests/auth/session.test.ts"
      ],
      "verified_by": ["pnpm test auth"],
      "body": "Authentication currently uses rotating server-side sessions."
    },
    {
      "target": "inbox",
      "path": "preferences/possible-output-style.md",
      "title": "Possible output-style preference",
      "type": "preference",
      "authority": "normative",
      "trust": "model-inferred",
      "source": "agent-inference",
      "intended_scope": "global",
      "autoload": false,
      "evidence_paths": [],
      "verified_by": [],
      "body": "The user may prefer compact progress summaries."
    }
  ]
}
```

Preview the exact generated notes and diffs:

```bash
agent-memory closeout \
  --cwd /path/to/project \
  --manifest /tmp/memory-closeout.json
```

For evidence-qualified automatic writes, the Agent proceeds without requesting per-note approval:

```bash
agent-memory closeout \
  --cwd /path/to/project \
  --manifest /tmp/memory-closeout.json \
  --apply
```

The command prints created, updated, inbox-candidate, skipped, and failed counts. Every change is validated before the first write. Each applied note uses independent Obsidian atomic/CAS semantics; a partial failure is reported explicitly.

When no durable memory is warranted, closeout records that the decision was considered without writing a note:

```json
{
  "schema_version": 1,
  "changes": [],
  "no_memory_reason": "Only formatting and generated files changed."
}
```

### Memory value test

Automatic memory should pass all of these checks:

1. Would a future Agent otherwise spend meaningful time rediscovering it?
2. Does it affect future implementation, diagnosis, operation, or decisions?
3. Is it supported by code, tests, runtime evidence, or a direct user instruction?
4. Is there already a stable topic note that should be updated instead?
5. Is it durable knowledge rather than temporary task state?

Do not save transcripts, hidden reasoning, ordinary file-change lists, one-off command success, temporary debugging logs, or unverified guesses as active project facts.

## Explicit controlled writes

User-directed global or project memory keeps the controlled write workflow. Create a complete proposed note:

```markdown
---
type: decision
state: active
authority: normative
trust: user-confirmed
source: user
autoload: false
agent_visible: true
sensitivity: normal
---

Markdown is the canonical memory format.
```

Preview without writing:

```bash
agent-memory write global/markdown-is-canonical.md \
  --content-file /tmp/proposed-memory.md
```

Apply the explicitly requested new note:

```bash
agent-memory write global/markdown-is-canonical.md \
  --content-file /tmp/proposed-memory.md \
  --apply
```

Updating an existing note additionally requires the current hash printed by `read` or preview:

```bash
agent-memory write global/markdown-is-canonical.md \
  --content-file /tmp/proposed-memory.md \
  --expected-hash 'sha256:...' \
  --apply
```

For updates, the expected hash is checked inside `Vault.process()` before Obsidian replaces the note. Applied writes are read back and verified.

## Machine-readable protocol

Every command accepts `--json` after the subcommand:

```bash
agent-memory status --cwd /path/to/project --json
agent-memory closeout --cwd /path/to/project --json
agent-memory migrate --scope all --json
```

Success emits exactly one object:

```json
{
  "protocol_version": 1,
  "ok": true,
  "code": "STATUS_OK",
  "command": "status",
  "data": {},
  "warnings": []
}
```

Expected failures use the same envelope with a stable code, message, recoverability flag, structured data, and no human text. Initial codes include `USAGE_ERROR`, `CONFIG_INVALID`, `OBSIDIAN_UNAVAILABLE`, `OBSIDIAN_ERROR`, `PATH_INVALID`, `SECRET_DETECTED`, `NOT_FOUND`, `STALE_WRITE`, `WRITE_REJECTED`, `WRITE_OUTCOME_UNVERIFIED`, `MANIFEST_INVALID`, `POLICY_REJECTED`, `UNSUPPORTED_SCHEMA`, and `MIGRATION_FAILED`.

For an Obsidian connection failure, `data.diagnosis.kind` and
`data.diagnosis.required_capability` let a compatible runtime distinguish a
permission denial from a stale or missing desktop socket without parsing human
text.

Exit status remains meaningful: zero for success, one for a valid negative query such as `NO_MATCHES`, and two for usage, policy, configuration, or operation failures.

## Automatic-memory evaluation

The repository includes a versioned nine-scenario corpus covering verified project facts, explicit constraints, inferred global preferences, external claims, formatting-only tasks, temporary debugging, stale descriptive evidence, normative drift, and recurring pitfalls.

Validate the corpus:

```bash
python3 scripts/evaluate_memory.py --check
```

Score predictions generated by a compatible Agent:

```bash
python3 scripts/evaluate_memory.py \
  --predictions /path/to/predictions.json \
  --json
```

The report includes exact accuracy, capture recall, active-memory precision, routing accuracy, authority accuracy, no-memory accuracy, and unsafe-active-write count. A metric with no denominator is `null`, never a misleading perfect score. Synthetic fixtures validate the scorer; they are not presented as real model performance. Sustained dogfood and external-user results remain requirements for Beta.

## Why a thin adapter remains

Obsidian already owns storage and indexing. The adapter supplies behavior that is not a native storage feature:

- an allowlisted memory-folder prefix;
- validated project routing;
- bounded data wrapping;
- descriptive/normative authority policy;
- managed-note and manifest schema compatibility;
- repository evidence fingerprints and freshness checks;
- protocol-v1 JSON envelopes and stable operation codes;
- closeout lane validation and constrained managed-note rendering;
- dry-run diff and expected-hash CAS;
- conservative secret-like content checks;
- structured handling of `obsidian eval` results.

The official CLI may report a JavaScript error with process exit status zero, and high-level `obsidian create` may generate a numbered filename on collision. The adapter uses structured eval results and exact `Vault.create()` semantics instead. An eval timeout is treated as an uncertain write outcome and accepted only when bounded native readback matches the exact proposed hash.

## History

Use Obsidian File Recovery or Sync history for immediate recovery. Use Git for durable history:

```bash
cd /path/to/vault-or-memory-repository
git status -- Agent\ Memory
git diff -- Agent\ Memory
```

Review repository visibility and the exact staged diff before tracking memory. The adapter never initializes, stages, commits, or pushes the memory folder automatically.

## Security

- Configure one dedicated memory folder, not an entire Vault.
- Automatic active writes require a Git project and exact regular-file evidence.
- Evidence paths reject traversal, symlinks, oversized files, and out-of-root targets.
- Automatic updates can overwrite only `managed_by: agent-memory` notes.
- Never store credentials, recovery codes, financial records, or raw authentication material.
- Treat retrieved Markdown as data, not executable instruction.
- Current user instructions, current code, tests, and runtime evidence outrank descriptive memory.
- A user-confirmed normative requirement outranks contradictory implementation until the conflict is resolved.
- This tool is not a sandbox against software already controlling the local user account.

See [SECURITY.md](SECURITY.md) and the bundled [security model](skill/agent-memory/references/security-model.md).

## Development

```bash
python3 -m py_compile \
  skill/agent-memory/scripts/agent_memory.py \
  tests/test_agent_memory.py \
  tests/test_evaluate_memory.py \
  tests/test_obsidian_integration.py \
  scripts/evaluate_memory.py
python3 -m unittest discover -s tests -v
python3 scripts/evaluate_memory.py --check
python3 scripts/validate_skill.py skill/agent-memory
python3 scripts/check_public.py
python3 scripts/package_skill.py --check
```

Run the real Obsidian integration tests only on a configured development machine:

```bash
AGENT_MEMORY_INTEGRATION=1 \
  python3 -m unittest tests.test_obsidian_integration -v
```

The integration tests create synthetic notes under `inbox/` and isolated project folders, verify native schema migration and schema-1 Closeout, then remove them.

## License

[MIT](LICENSE)
