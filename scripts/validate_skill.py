#!/usr/bin/env python3
"""Minimal stdlib validator for an Agent Skills package."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as error:
        raise ValueError("SKILL.md frontmatter is not closed") from error
    metadata: dict[str, str] = {}
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not match:
            continue
        key, value = match.groups()
        value = value.strip()
        if value.startswith('"') and value.endswith('"'):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                pass
        metadata[key] = str(value)
    return metadata, "\n".join(lines[end + 1 :])


def validate(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_dir = skill_dir.resolve()
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file() or skill_file.is_symlink():
        return [f"missing regular SKILL.md: {skill_file}"]
    try:
        text = skill_file.read_text(encoding="utf-8")
        metadata, _ = parse_frontmatter(text)
    except (OSError, UnicodeDecodeError, ValueError) as error:
        return [str(error)]

    name = metadata.get("name", "")
    description = metadata.get("description", "")
    if not name:
        errors.append("frontmatter name is required")
    elif len(name) > 64 or not NAME_RE.fullmatch(name):
        errors.append("name must be <=64 lowercase alphanumeric/hyphen characters without edge/consecutive hyphens")
    elif name != skill_dir.name:
        errors.append(f"name must match directory: {name!r} != {skill_dir.name!r}")
    if not description:
        errors.append("frontmatter description is required")
    elif len(description) > 1024:
        errors.append("description exceeds 1024 characters")
    compatibility = metadata.get("compatibility", "")
    if compatibility and len(compatibility) > 500:
        errors.append("compatibility exceeds 500 characters")
    if len(text.splitlines()) > 500:
        errors.append("SKILL.md exceeds the recommended 500 lines")

    for path in sorted(skill_dir.rglob("*")):
        if path.is_symlink():
            errors.append(f"symlinks are not allowed in the package: {path.relative_to(skill_dir)}")
        elif path.is_file() and path.stat().st_size > 1_000_000:
            errors.append(f"package file exceeds 1 MB: {path.relative_to(skill_dir)}")

    for target in LINK_RE.findall(text):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        clean = target.split("#", 1)[0]
        resolved = (skill_dir / clean).resolve()
        try:
            resolved.relative_to(skill_dir)
        except ValueError:
            errors.append(f"reference escapes skill directory: {target}")
            continue
        if not resolved.exists():
            errors.append(f"missing referenced file: {target}")

    cli = skill_dir / "scripts" / "agent_memory.py"
    if not cli.is_file():
        errors.append("missing scripts/agent_memory.py")
    else:
        first_line = cli.read_text(encoding="utf-8").splitlines()[0]
        if first_line != "#!/usr/bin/env python3":
            errors.append("agent_memory.py must use the portable python3 shebang")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("skill_dir", nargs="?", default="skill/agent-memory")
    args = parser.parse_args()
    errors = validate(Path(args.skill_dir))
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"validated: {Path(args.skill_dir)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
