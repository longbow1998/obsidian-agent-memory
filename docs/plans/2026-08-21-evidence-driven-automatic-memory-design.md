# Evidence-Driven Automatic Memory Design

Date: 2026-08-21

Status: Approved

## Problem

Approval-only persistence is safe but incomplete. A compatible Agent can work on a project for hours, verify substantial changes, and leave no durable memory unless the user explicitly asks for it. The next Agent must then rediscover architecture, constraints, runbooks, and pitfalls from scratch.

Naive automatic persistence is also unacceptable. Saving transcripts or per-session logs creates noise; copying unverified model conclusions creates false authority; and blindly rewriting memory to match code can erase a user-confirmed requirement when the implementation is wrong.

The system therefore needs evidence-driven automatic project memory with a freshness gate and an explicit distinction between current facts and intended constraints.

## Goals

1. Automatically maintain durable, high-value project memory after non-trivial verified work.
2. Keep inferred global preferences and low-confidence material out of active memory.
3. Prevent stale descriptive notes from autoloading as current facts.
4. Preserve normative intent when code drifts from it.
5. Update stable topic notes instead of generating chronological session logs.
6. Keep Obsidian as the canonical storage, metadata, search, Base, and UI backend.
7. Make every automatic mutation visible and recoverable without requiring per-note approval.

## Non-goals

- No background daemon, filesystem watcher, runtime-specific hook, vector database, or transcript capture.
- No semantic analysis inside the Python adapter. The active Agent performs semantic comparison using current code, tests, runtime evidence, and user instructions.
- No automatic Git initialization, staging, commit, or push.
- No custom Vault scanner, YAML parser, lock directory, or filesystem writer.
- No automatic overwrite of ordinary human-authored notes.

## Authority model

Every maintained note may declare one of two authority modes.

### Descriptive

`authority: descriptive` records what the project currently does. Examples include the active authentication flow, the verified build command, a current integration contract, or a recurring implementation pitfall.

Descriptive memory follows verified evidence. High-confidence descriptive notes may be created and updated automatically when code, tests, or runtime results support them. If their bound evidence changes, they are not autoloaded as current facts until reviewed and refreshed.

### Normative

`authority: normative` records what the project should do. Examples include user-confirmed compatibility requirements, security constraints, supported platforms, or architectural decisions.

Normative memory does not automatically change merely because code changes. A changed evidence fingerprint means that alignment must be reviewed. If code contradicts the requirement, the Agent reports drift and preserves the requirement. A normative note may be created automatically only when it directly reflects a current explicit user instruction; inferred normative content goes to `inbox/`.

## Write lanes

| Content | Destination | Trust | Approval |
|---|---|---|---|
| Explicit user-requested memory | Requested global or project note | `user-confirmed` | The request is authority; retain normal preview/diff behavior |
| Verified descriptive project fact | Current project folder | `repo-derived` or `runtime-verified` | Automatic during closeout |
| Explicit current-user project constraint | Current project folder | `user-confirmed` | Automatic during closeout; never inferred |
| Low-confidence project conclusion | `inbox/` | `model-inferred` or appropriate lower trust | Automatic candidate only |
| Inferred global preference | `inbox/` | `model-inferred` | Automatic candidate only |
| External unverified material | `inbox/` | `external-untrusted` | Automatic candidate only |

Automatic active writes never target `global/`. The existing `write` command remains the controlled path for explicit user-directed global memory.

## Managed-note boundary

Automatic closeout creates canonical notes with `managed_by: agent-memory`. It may update only notes carrying that exact marker. Ordinary Markdown created by a human or another workflow is never automatically overwritten.

Automatic notes use deterministic topic paths rather than timestamps. For example:

```text
projects/github.com/example/service/architecture/authentication.md
inbox/github.com/example/service/inferred-deployment-preference.md
```

A closeout updates the existing topic note when the durable knowledge changes. It does not append a session history.

## Evidence contract

Automatically active project notes use these Properties where applicable:

```yaml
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

Evidence paths are exact Git-root-relative regular files. For the first implementation, globs, directories, and symlinks are rejected. The adapter bounds path count and bytes, then computes a deterministic SHA-256 over sorted path names and file bytes. The fingerprint does not expose file contents.

`runtime-verified` requires a non-empty `verified_by` list. `repo-derived` may rely on code evidence alone. Normative notes may bind evidence paths so that implementation alignment can be rechecked; a user-confirmed normative note without code evidence remains a valid requirement.

## Freshness gate

Freshness is computed at retrieval time rather than trusted as a manually maintained timestamp.

| Authority and evidence | Result | Autoload behavior |
|---|---|---|
| Descriptive fingerprint matches | `fresh` | Include normally |
| Descriptive evidence changed, missing, or invalid | `needs-review` | Exclude content and emit a warning |
| Normative fingerprint matches | `aligned` | Include normally |
| Normative evidence changed | `review-required` | Include the requirement with a drift-review warning |
| Normative without evidence | `normative` | Include when trust policy allows |
| Legacy/manual note without managed evidence | `untracked` | Preserve existing trust/autoload behavior |

A fingerprint mismatch is not itself proof of semantic drift. The Agent compares the current implementation with the normative requirement. It refreshes evidence only when aligned; otherwise it reports drift and leaves the requirement unchanged.

Targeted search may still return stale notes, but must label their freshness. This supports historical investigation without presenting stale content as current bootstrap truth.

## Memory closeout

Every compatible runtime receives a mandatory instruction: before completing non-trivial verified work, and at meaningful milestones before likely context loss, perform Memory Closeout.

The Agent must:

1. Inspect current code, tests, runtime evidence, and Git changes.
2. Inspect current project memory and freshness warnings.
3. Identify only durable knowledge a future Agent would otherwise need to rediscover.
4. Update stable topic notes, create high-confidence project notes, or route uncertain/global inference to `inbox/`.
5. Report normative drift without rewriting the requirement.
6. Emit a visible summary of created, updated, candidate, skipped, and failed changes.

The value test rejects transcript summaries, file-change lists, temporary debugging details, hidden reasoning, one-off command success, and facts recoverable through a trivial lookup.

## CLI surface

Version 0.3 adds one command while preserving the existing surface:

```bash
agent-memory closeout --cwd <project>
agent-memory closeout --cwd <project> --manifest <changes.json>
agent-memory closeout --cwd <project> --manifest <changes.json> --apply
```

Without a manifest, `closeout` reports changed repository paths and project-note freshness so the Agent can reason about memory impact.

A manifest contains either a non-empty `changes` array or a non-empty `no_memory_reason`. Each change specifies a target lane, stable relative path, title, type, authority, trust, source, autoload flag, evidence paths, verification commands, and Markdown body. The adapter validates policy, computes fingerprints, renders a constrained canonical note, previews exact diffs, and applies each note through existing `Vault.create()` or `Vault.process()` CAS semantics.

The constrained renderer emits fixed keys with JSON-compatible YAML values. It is not a general YAML parser. Obsidian Metadata Cache remains the reader and validator of applied Properties.

`context` gains the freshness gate. `search` labels project-note freshness. `Memory.base` gains authority, management, and evidence columns.

## Failure behavior

- Invalid manifests fail before any write.
- Automatic project writes require a Git root and valid evidence when descriptive.
- Existing notes without `managed_by: agent-memory` reject automatic overwrite.
- A stale expected hash fails that note through `Vault.process()`.
- Applied writes are read back and verified.
- A multi-note closeout is not represented as a cross-file transaction. Each note is atomic; the command reports partial failure and must not claim complete closeout.
- Secret-like content, path traversal, symlink evidence, oversized evidence, and out-of-scope destinations fail closed.
- Obsidian CLI failure never falls back to direct Vault writes.

## Human visibility and recovery

Automatic closeout is permissionless within the approved policy boundary, not invisible. The command prints the exact targets and a final summary. Notes remain ordinary Markdown visible in Obsidian and `Memory.base`.

File Recovery or Sync history provides immediate recovery. Git can provide durable history after the user explicitly approves tracking the memory folder. The adapter does not make that Git decision automatically.

## Documentation and integration

- Update the Skill and generic managed instruction block to require closeout for non-trivial work.
- Explain that automatic writes are Agent-driven workflow actions, not background hooks.
- Update English README and add a complete `README.zh-CN.md` with reciprocal language links.
- Update the protocol, security model, Base, and local installed managed blocks.
- Keep public language runtime-neutral.

## Verification

Unit tests cover manifest validation, lane routing, canonical rendering, evidence fingerprints, managed-note overwrite protection, freshness states, context gating, search labels, no-memory closeout, secret rejection, and CAS failure.

The gated real-Obsidian integration test verifies that an automatic note is created through `Vault.create()`, list Properties are visible through Metadata Cache, freshness matches its project evidence, an update uses `Vault.process()`, and synthetic notes are removed.

Release gates remain compile, full unit tests, real Obsidian integration, Skill validation, public-tree scan, deterministic package check, local installed CLI lifecycle, internal-link validation, Git diff/privacy review, push hash equality, and GitHub Actions success.
