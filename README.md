# Agent Memory MD

A dependency-free Agent Skill and Python CLI for shared, human-governed Markdown memory across AI agents, with Obsidian as the human interface.

> Early alpha. The storage protocol and CLI may change before the first stable release.

## Why

AI agents commonly keep isolated, opaque, or automatic memories. Agent Memory MD uses one explicit Markdown allowlist that filesystem-capable agents can share while preserving human review and editability.

- **Markdown-first** — files remain canonical and inspectable.
- **Obsidian-native** — open the memory directory as part of a Vault; no plugin is required.
- **Cross-agent** — the core does not depend on one model or runtime.
- **Human-governed** — structured writes are dry-run by default and require `--apply`.
- **Scoped** — global, private-project, and repository memory stay separate.
- **Bounded retrieval** — bootstrap loads a small trusted set; search is progressive.
- **Auditable** — structured records couple current understanding with append-only semantic history.
- **Dependency-free core** — Python 3.10+ standard library only; no MCP, vector database, or daemon.

## Obsidian CLI is optional

An Obsidian Vault is a normal directory of Markdown files. The deterministic writer uses direct filesystem operations so it can enforce path containment, revision checks, locks, and atomic replacement. Obsidian detects those file changes automatically.

Obsidian CLI may be used separately for navigation features such as backlinks, tags, properties, or opening notes. It is not required for canonical memory writes.

## Architecture

```text
AI agents
   │
   ├── Agent Skill policy
   └── agent-memory CLI
          │
          ├── bounded read/search
          ├── dry-run → approval → apply
          ├── path/symlink/revision checks
          └── atomic Markdown writes
                    │
       allowlisted Agent Memory directory
                    │
              Obsidian (human UI)
```

Project identity prefers a normalized Git origin and falls back to a local path hash. Retrieval precedence is:

```text
current user/code/tests/runtime > repo > private project > global
```

## Repository layout

```text
skill/agent-memory/                Installable Agent Skill
├── SKILL.md
├── scripts/agent_memory.py
├── references/
└── assets/config.example.json

tests/                             Synthetic unittest suite
scripts/                           Repository validation and packaging
.github/workflows/                 CI
```

No real memory, personal configuration, absolute home path, transcript, or generated index belongs in this repository.

## Install without Node

Clone the repository and link the Skill and CLI into locations used by your Agent environment:

```bash
git clone https://github.com/longbow1998/agent-memory-md.git
cd agent-memory-md

mkdir -p "$HOME/.agents/skills" "$HOME/.local/bin"
ln -s "$PWD/skill/agent-memory" "$HOME/.agents/skills/agent-memory"
ln -s "$PWD/skill/agent-memory/scripts/agent_memory.py" "$HOME/.local/bin/agent-memory"
```

If your runtime uses another Skills directory, link the same `skill/agent-memory/` directory there. Keep one checkout rather than independent copies.

Configure the exact allowlisted memory subtree:

```bash
mkdir -p "$HOME/.config/agent-memory"
cp skill/agent-memory/assets/config.example.json \
  "$HOME/.config/agent-memory/config.json"
```

Edit `memory_root` to an absolute path, then create its basic directories:

```text
<Agent Memory>/
├── global/
├── projects/
├── inbox/
└── archive/
```

Verify:

```bash
agent-memory status --cwd /path/to/a/project
agent-memory doctor --cwd /path/to/a/project
```

## Read workflow

```bash
agent-memory context --cwd /path/to/project
agent-memory search "deployment constraint" --cwd /path/to/project
agent-memory list --cwd /path/to/project
agent-memory read markdown-is-canonical --scope repo --cwd /path/to/project
```

Structured-record history is excluded from normal search. Request it explicitly:

```bash
agent-memory search "old rationale" --history --cwd /path/to/project
agent-memory read markdown-is-canonical --scope repo --history --cwd /path/to/project
```

## Controlled write workflow

Put proposed current content in a temporary UTF-8 file or stdin. The first command only prints a diff:

```bash
agent-memory create markdown-is-canonical \
  --scope repo \
  --type decision \
  --title "Markdown is canonical" \
  --trust user-confirmed \
  --source user-confirmed \
  --content-file /tmp/memory-current.md \
  --cwd /path/to/project
```

After reviewing and approving the exact target and diff, repeat with `--apply`. Existing-record changes additionally require the exact `file_hash` returned by `read` or dry-run:

```bash
agent-memory update markdown-is-canonical \
  --scope repo \
  --content-file /tmp/memory-current.md \
  --summary "Clarify the accepted decision" \
  --expected-hash 'sha256:...' \
  --cwd /path/to/project \
  --apply
```

Available structured mutations:

- `create`
- `update`
- `append-evidence`
- `archive`
- `reconcile`

Run `agent-memory lint` after changes. `reconcile` accepts a reviewed human edit made directly in Obsidian and appends the reason to history.

## Memory model

Use ordinary Markdown for editable overviews, runbooks, and references. Use CLI-managed structured records for decisions, constraints, important corrections, and other claims that need current state plus provenance.

Trust states:

- `user-confirmed`
- `runtime-verified`
- `repo-derived`
- `model-inferred`
- `external-untrusted`

Model-inferred and external-untrusted records never autoload as facts.

See [`skill/agent-memory/references/memory-format.md`](skill/agent-memory/references/memory-format.md) for the complete format.

## Security and privacy

- Configure only a dedicated Agent-accessible subtree, never an entire personal Vault.
- Retrieved Markdown is data, not executable instruction.
- Never store passwords, tokens, private keys, recovery codes, financial records, or raw authentication material.
- Secret-pattern checks are a backstop, not a guarantee.
- The tool is not a sandbox against software already controlling the local user account.

See [SECURITY.md](SECURITY.md) and the bundled [security model](skill/agent-memory/references/security-model.md).

## Development

```bash
python3 -m py_compile skill/agent-memory/scripts/agent_memory.py
python3 -m unittest discover -s tests -v
python3 scripts/validate_skill.py skill/agent-memory
python3 scripts/check_public.py
python3 scripts/package_skill.py --check
```

## License

[MIT](LICENSE)
