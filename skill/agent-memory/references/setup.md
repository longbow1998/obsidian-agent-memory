# Setup and project-id checks

## First-time setup

Run once for a new Vault, after the user agrees. Parent folders are created automatically:

```bash
perl -we 'alarm 20; exec @ARGV' obsidian vault="<vault>" create path="<memory>/Home.md" content='<intro text>'
perl -we 'alarm 20; exec @ARGV' obsidian vault="<vault>" create path="<memory>/Memory.base" content='<Base definition from references/memory-format.md, with <memory> replaced>'
perl -we 'alarm 20; exec @ARGV' obsidian vault="<vault>" create path="<memory>/global/README.md" content='- Cross-project preferences, curated by the human.'
```

`projects/`, `inbox/` and `archive/` appear when their first note is written. No other initialization exists.

## Project-id test vectors

The recipe in SKILL.md "Project identity" must produce exactly these ids. Re-check them after any change to it, in `sh`, `bash` and `zsh`.

| Input | Project id |
|---|---|
| `git@github.com:example-user/demo-app.git` | `github.com/example-user/demo-app` |
| `https://git.example.com/team-name/sample-service.git` | `git.example.com/team-name/sample-service` |
| `https://<user>:<token>@git.example.com/team-name/sample-service.git` | `git.example.com/team-name/sample-service` |
| `ssh://git@git.example.com:2222/team-name/sample-service.git` | `git.example.com/team-name/sample-service` |
| `https://user@github.com/example-user/demo-app/` | `github.com/example-user/demo-app` |
| `git@github.com:1234/repo.git` | `github.com/1234/repo` |
| no remote, repository root (or cwd) `/x/SampleApp` | `local/SampleApp-f38bb1ebee` |
