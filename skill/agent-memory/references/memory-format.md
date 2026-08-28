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

- `global/`: explicit cross-project preferences; written only on explicit user request.
- `projects/`: project-specific active memory, one folder per repository.
- `inbox/`: low-confidence candidates and inferred preferences; always `autoload: false`.
- `archive/`: retired notes; archiving is a move, not a property change.

There are no per-Agent directories and no per-Agent memory. Configuration names one Vault and one Vault-relative folder:

```json
{
  "vault": "My Vault",
  "memory_folder": "Agent Memory"
}
```

## Note format

Every memory is ordinary Markdown with at most three Properties:

```yaml
---
authority: descriptive
autoload: true
evidence:
  - src/auth/session.ts
---

# Authentication architecture

Body written for humans first.
```

- `authority`: `descriptive` (what the code does today) or `normative` (what the user required).
- `autoload`: whether task-start loading may include the note. Everything in `inbox/` must be `false`.
- `evidence`: Git-root-relative paths to the files that justify a descriptive note. Normative notes omit it.

There is no schema version, management marker, trust ladder, state machine, or timestamp set. Ordinary human notes may carry any Properties and are never modified by the agent without user approval.

One stable topic per note. No session logs, transcripts, dated entries, or in-file History sections.

## Freshness

Freshness is judged, not computed. Before relying on a descriptive note, compare it against the current state of its `evidence` files:

- evidence unchanged and consistent → treat as current;
- evidence changed materially or no longer exists → treat as stale: do not act on it, refresh it at closeout;
- a normative note that conflicts with current code is drift: report it, never rewrite the requirement to match code.

Legacy notes written by earlier versions of this skill carry additional Properties (`schema_version`, `managed_by`, `trust`, `state`, and others). Leave them in place; they are refreshed into the current format the next time closeout updates them, and no migration step exists.

## Closeout

Closeout is a workflow in SKILL.md, not a command. Audit the session's verified outcomes and existing notes, then create, update, merge, or skip notes through the standard write recipes, and report counts. An explicit no-memory outcome is stated in conversation, not stored as a note.

## Retrieval

```bash
obsidian search query='[autoload:true]' path="<memory>/global" limit=20 format=json
obsidian search query='[autoload:true]' path="<memory>/projects/<id>" limit=20 format=json
obsidian search:context query="<terms>" path="<memory>/projects/<id>" limit=5
```

Retrieval covers `global/` and the current project folder only. `inbox/`, `archive/`, and the rest of the Vault are out of scope for automatic loading; the human reviews inbox candidates in Obsidian and promotes them by moving the note and setting `autoload`.

## Bases

`Memory.base` is the human-facing index:

```yaml
filters:
  and:
    - file.ext == "md"
    - or:
        - file.inFolder("<memory>/global")
        - file.inFolder("<memory>/projects")
properties:
  authority:
    displayName: Authority
  autoload:
    displayName: Autoload
  evidence:
    displayName: Evidence
views:
  - type: table
    name: Active
    order:
      - file.name
      - authority
      - autoload
      - evidence
      - file.mtime
  - type: table
    name: Autoload
    filters:
      and:
        - autoload == true
    order:
      - file.name
      - authority
      - file.mtime
```

Replace the folder path with the configured memory folder. Machine access uses `obsidian base:query path=... view=Active format=json`. Customize views in Obsidian; do not generate a second index.

## History and recovery

No revision machinery lives inside notes. Recovery and history come from Obsidian File Recovery, the trash, Sync history, and Git when the user chooses to track the folder. The agent never initializes, stages, commits, or pushes memory automatically.
