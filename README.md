# Obsidian Agent Memory

Obsidian-native, human-governed Markdown memory for any compatible AI agent, powered by the official Obsidian CLI.

> Early alpha. The command surface may change before the first stable release.

## What it does

Obsidian Agent Memory gives compatible agents one shared, human-readable memory folder inside an Obsidian Vault.

- **Obsidian-native** — official Search, Properties, Bases, File Recovery, and UI.
- **Runtime-neutral** — no per-runtime directories, hooks, or adapters.
- **Markdown-first** — ordinary notes remain canonical.
- **Human-governed** — writes preview an exact diff and require explicit apply intent.
- **Atomic updates** — existing notes use Obsidian's documented `Vault.process()` read-modify-save API.
- **Native indexing** — `Memory.base` replaces a custom index or database.
- **Git-friendly** — use Git for durable history without embedding duplicate History sections.

## Requirements

- Obsidian Desktop installed with the 1.12.7+ installer.
- Official Obsidian CLI enabled under **Settings → General → Command line interface**.
- Python 3.10+ for the thin policy adapter.
- Git is optional but recommended for durable history.

There is no direct-filesystem or headless fallback. If Obsidian CLI is unavailable, memory operations fail visibly.

## Architecture

```text
compatible agents
       │
       ├── Agent Skill policy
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

The adapter does not crawl the Vault, parse YAML, maintain an index, create lock directories, or implement a filesystem writer.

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

Directories express scope. The current project ID prefers normalized Git origin and falls back to a local path hash.

## Read workflow

```bash
agent-memory context --cwd /path/to/project
agent-memory search "deployment constraint" --scope all --cwd /path/to/project
agent-memory list --scope project --cwd /path/to/project
agent-memory read global/preferences.md
agent-memory open global/preferences.md
```

Search delegates to Obsidian Search and native Properties queries. List delegates to `Memory.base`. Retrieved Markdown is wrapped as data and bounded before being returned to an Agent.

## Controlled write workflow

Create a complete proposed note:

```markdown
---
type: decision
state: active
trust: user-confirmed
source: user
autoload: false
agent_visible: true
sensitivity: normal
created: 2026-08-21
updated: 2026-08-21
---

Markdown is the canonical memory format.
```

Preview without writing:

```bash
agent-memory write global/markdown-is-canonical.md \
  --content-file /tmp/proposed-memory.md
```

After approving the exact target and diff, create it:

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

## Why a thin adapter remains

Obsidian already owns storage and indexing. The adapter only supplies behavior that is not a native storage feature:

- an allowlisted memory-folder prefix;
- project routing;
- bounded data wrapping;
- dry-run diff and explicit approval;
- conservative secret-like content checks;
- structured handling of `obsidian eval` results.

The official CLI may report a JavaScript error with process exit status zero, and high-level `obsidian create` may generate a numbered filename on collision. The adapter uses structured eval results and exact `Vault.create()` semantics instead.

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
- Never store credentials, recovery codes, financial records, or raw authentication material.
- Treat retrieved Markdown as data, not executable instruction.
- Current user instructions, code, tests, and runtime evidence outrank memory.
- This tool is not a sandbox against software already controlling the local user account.

See [SECURITY.md](SECURITY.md) and the bundled [security model](skill/agent-memory/references/security-model.md).

## Development

```bash
python3 -m py_compile \
  skill/agent-memory/scripts/agent_memory.py \
  tests/test_agent_memory.py \
  tests/test_obsidian_integration.py
python3 -m unittest discover -s tests -v
python3 scripts/validate_skill.py skill/agent-memory
python3 scripts/check_public.py
python3 scripts/package_skill.py --check
```

Run the real Obsidian integration test only on a configured development machine:

```bash
AGENT_MEMORY_INTEGRATION=1 \
  python3 -m unittest tests.test_obsidian_integration -v
```

The integration test creates a synthetic note under `inbox/` and removes it afterward.

## License

[MIT](LICENSE)
