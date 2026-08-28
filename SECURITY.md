# Security Policy

## Supported versions

This project is early alpha. Security fixes apply to the current default branch.

## Reporting

Use GitHub private vulnerability reporting when available. Do not open a public issue containing credentials, private Vault content, personal paths, or an exploit that exposes user data.

## Intended boundary

Obsidian Agent Memory requires Obsidian Desktop and the official Obsidian CLI. It restricts its operations to one configured Vault-relative memory folder and delegates all storage, search, and writes to official CLI commands.

Closeout may automatically maintain the current project's notes and route low-confidence material to `inbox/`. It cannot automatically write active global memory and must report human-looking notes before touching them. Every write the agent makes is reported in conversation; there is no background daemon or transcript capture.

This skill is policy, not a sandbox. It consists of prompt rules and documented command recipes; it provides no encryption, no concurrency control, and no protection against software already able to execute arbitrary commands as the local user. Recovery from mistakes relies on Obsidian File Recovery, the trash, and optional Git history. Never store credentials or highly sensitive personal data in Agent memory.

The agent never tracks or pushes memory to Git automatically. Review repository visibility and staged content before committing Vault notes.

See [`skill/agent-memory/references/security-model.md`](skill/agent-memory/references/security-model.md) for details.
