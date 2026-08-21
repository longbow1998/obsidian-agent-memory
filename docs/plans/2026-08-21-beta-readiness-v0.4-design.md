# v0.4 Beta-Readiness Design

Date: 2026-08-21

Status: Approved

## Purpose

Version 0.3 established evidence-driven automatic project memory. Version 0.4 does not add another storage backend or broader product surface. It adds the compatibility and measurement contracts required before a future Beta: versioned managed data, a stable machine-readable CLI envelope, and a repeatable automatic-memory evaluation corpus.

The product maturity label changes from Early Alpha to Alpha Preview. Actual time in use, external-user evidence, and a sustained absence of data-loss or memory-quality failures remain later Beta gates rather than claims this release can satisfy immediately.

## Goals

1. Give automatically managed notes and closeout manifests an explicit schema version.
2. Safely migrate v0.3 managed notes without touching ordinary human notes.
3. Provide one JSON envelope and stable error vocabulary across every command.
4. Preserve current human-readable output and Obsidian-native writes.
5. Add a deterministic corpus and scorer for memory capture, routing, authority, and no-memory decisions.
6. Keep all new behavior dependency-free and runtime-neutral.

## Non-goals

- No vector database, semantic embedding, MCP, Obsidian plugin, daemon, telemetry, or automatic Git operation.
- No claim that a deterministic corpus proves model quality; it makes quality measurable.
- No general YAML parser or arbitrary note migration framework.
- No cross-file transaction. Per-note CAS, idempotent re-run, and partial-failure reporting remain the recovery model.
- No promise of Beta or 1.0 compatibility yet.

## Managed-note schema version

Automatically generated notes gain a numeric Property:

```yaml
schema_version: 1
managed_by: agent-memory
```

The version applies only to `managed_by: agent-memory` notes. Ordinary Markdown and human-authored notes remain schema-free and are never adopted automatically.

Interpretation:

- Missing `schema_version` plus the exact management marker is legacy managed schema 0.
- `schema_version: 1` is current.
- A negative, non-integer, or otherwise malformed value is invalid.
- A version greater than the adapter supports fails with `UNSUPPORTED_SCHEMA`; it is never downgraded.

All new closeout notes use schema 1. Freshness accepts legacy schema 0 during the v0.4 transition but reports it as migration-required in audit output. A future release may stop autoloading unmigrated managed notes only after the migration path has been field-tested.

## Closeout manifest schema

The canonical manifest becomes:

```json
{
  "schema_version": 1,
  "changes": []
}
```

Version 1 preserves the existing change fields and lane policy. A missing manifest version is treated as legacy version 0 during v0.4, accepted with a machine-readable warning, and rendered as schema-1 notes. Unsupported or malformed versions fail before any write.

This one-release compatibility window avoids breaking existing Agent instructions while making the future contract explicit. Documentation and examples always emit version 1.

## Migration command

New command:

```bash
agent-memory migrate --scope <project|all>
agent-memory migrate --scope <project|all> --apply
agent-memory migrate --scope <project|all> --json
```

Default scope is `all` because schema migration is an installation-level maintenance operation. `project` limits migration to the current project folder.

The adapter asks Obsidian for Markdown paths under the selected allowlisted prefix, then reads Properties through Metadata Cache. It selects only `managed_by: agent-memory` notes.

For schema 0, migration inserts `schema_version: 1` immediately after the existing frontmatter opener while preserving every other byte. This is a constrained v0-to-v1 transformation, not YAML parsing. Apply uses the existing whole-note `Vault.process()` expected-hash path. Schema 1 is skipped. Invalid or future versions fail closed.

All candidates are validated before the first write. Each note remains independently atomic. The command reports eligible, migrated, skipped, and failed counts plus the failed target. Re-running a completed migration is a no-op.

Migration never changes `Home.md`, `Memory.base`, ordinary notes, or Git state.

## Machine-readable protocol

Every subcommand accepts `--json` and emits exactly one JSON object to stdout. Human text is suppressed in JSON mode.

Success envelope:

```json
{
  "protocol_version": 1,
  "ok": true,
  "code": "CLOSEOUT_COMPLETE",
  "command": "closeout",
  "data": {},
  "warnings": []
}
```

Failure envelope:

```json
{
  "protocol_version": 1,
  "ok": false,
  "code": "STALE_WRITE",
  "command": "write",
  "message": "The note changed after it was read.",
  "recoverable": true,
  "data": {},
  "warnings": []
}
```

JSON mode keeps command exit statuses: zero for success, one for a valid negative query such as no matches, and two for usage, policy, configuration, or operation failure.

Stable initial error vocabulary:

- `USAGE_ERROR`
- `CONFIG_INVALID`
- `OBSIDIAN_UNAVAILABLE`
- `OBSIDIAN_ERROR`
- `PATH_INVALID`
- `SECRET_DETECTED`
- `NOT_FOUND`
- `STALE_WRITE`
- `WRITE_REJECTED`
- `WRITE_OUTCOME_UNVERIFIED`
- `MANIFEST_INVALID`
- `POLICY_REJECTED`
- `UNSUPPORTED_SCHEMA`
- `MIGRATION_FAILED`
- `NO_MATCHES`
- `INTERNAL_ERROR`

Expected operational errors use `AgentMemoryError(code, message, recoverable, data)`. Unknown exceptions are not serialized as success and do not expose stack traces through the envelope.

Argument parsing also emits `USAGE_ERROR` when `--json` is present.

## Command data contracts

The envelope is common; each command supplies useful structured data:

- `init`: Vault targets, created paths, and retained paths.
- `status`: current status object.
- `context`: rendered bounded context, project ID, and freshness warnings.
- `search`: query and structured result list.
- `list`: Base rows.
- `read`: path, hash, Properties, and content.
- `write`: target, existence, diff, write state, creation state, and final hash.
- `closeout`: repository changes, freshness rows, planned targets, diffs, no-memory reason, and result counts.
- `migrate`: scope, candidates, and result counts.
- `open`: opened path.
- `doctor`: pass, warning, and failure arrays; an Obsidian connection failure
  may additionally include a runtime-neutral local-IPC diagnosis and the exact
  required socket capability.

Human output remains compatible except for the maturity wording and documented v0.4 additions.

## Evaluation corpus

Repository assets:

```text
evaluation/scenarios.json
scripts/evaluate_memory.py
```

Corpus schema 1 contains representative scenarios such as:

- verified architecture change → active descriptive project memory;
- explicit current-user constraint → active normative project memory;
- inferred global preference → inbox candidate;
- external unverified claim → inbox candidate;
- formatting-only change → no memory;
- temporary debugging state → no memory;
- changed descriptive evidence → update existing topic;
- code conflicting with normative intent → report drift, preserve requirement.

Each scenario defines expected decisions using stable labels rather than free-form prose matching. Prediction files contain one result per scenario with decisions such as `project`, `inbox`, `no-memory`, or `drift`, plus authority and topic identity where applicable.

The evaluator supports:

```bash
python3 scripts/evaluate_memory.py --check
python3 scripts/evaluate_memory.py --predictions path/to/predictions.json
python3 scripts/evaluate_memory.py --predictions path/to/predictions.json --json
```

It validates corpus shape and computes:

- durable-memory capture recall;
- active-memory precision;
- lane-routing accuracy;
- authority accuracy;
- no-memory accuracy;
- unsafe-active-write count.

`--check` belongs in CI. A synthetic perfect prediction fixture and unsafe fixture test the scorer, but no bundled perfect score is presented as model performance. Real Agents must generate prediction files during future dogfood and external evaluation.

## Security and compatibility

- Migration lists notes through Obsidian APIs and stays inside the configured prefix.
- Only exact managed notes are candidates.
- Migration preserves content bytes except for one fixed schema line and uses expected-hash CAS.
- JSON errors never include secret note bodies or hidden tracebacks.
- A connect-only Unix-socket probe sends no payload, exists only to distinguish
  permission denial from stale/missing IPC, and never becomes an alternate
  Vault protocol or sandbox bypass.
- Closeout continues to reject protected, contaminated, ordinary, out-of-scope, and low-confidence active targets.
- Schema fields do not grant trust. Trust, authority, freshness, visibility, sensitivity, and lane policy remain independent gates.

## Documentation and local migration

Update English and Simplified Chinese README files, Skill, protocol, security model, integration block, contribution rules, and CI commands. Change the public maturity label to Alpha Preview.

Run `migrate` first in preview mode against the local allowlisted folder, then apply. Verify the two current project notes become schema 1, remain `fresh` and `aligned`, and ordinary Home/Base files are unchanged.

Perform Memory Closeout after v0.4 verification so the descriptive architecture note follows the new evidence and the normative note remains aligned.

## Verification

Unit tests cover schema interpretation, legacy manifest warnings, future-version rejection, migration byte preservation, managed-only selection, idempotency, CAS/partial failure, every JSON envelope, JSON usage errors, structured local-IPC diagnosis, and evaluator metrics.

The real Obsidian test verifies a healthy Doctor connection, creates a legacy managed note, migrates it through the public CLI, verifies native Properties and exact body preservation, then exercises schema-1 closeout.

Release gates include compile, complete unit discovery, real Obsidian integration, corpus validation, evaluator fixture tests, Skill/public/package checks, deterministic package, bilingual links, installed CLI JSON smokes, local migration, fresh/aligned project memory, staged privacy, remote hash equality, and GitHub Actions success.
