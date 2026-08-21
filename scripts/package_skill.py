#!/usr/bin/env python3
"""Create a deterministic .skill archive from the installable package."""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skill" / "agent-memory"
FIXED_TIME = (2020, 1, 1, 0, 0, 0)


def build(destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(SKILL_DIR.rglob("*")):
            if not path.is_file() or path.is_symlink() or "__pycache__" in path.parts:
                continue
            relative = Path("agent-memory") / path.relative_to(SKILL_DIR)
            info = zipfile.ZipInfo(str(relative), FIXED_TIME)
            mode = 0o755 if path.name == "agent_memory.py" else 0o644
            info.external_attr = (mode & 0xFFFF) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())


def validate_archive(path: Path) -> None:
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if "agent-memory/SKILL.md" not in names:
            raise ValueError("archive is missing agent-memory/SKILL.md")
        if any("__pycache__" in name or name.endswith((".pyc", "/README.md")) for name in names):
            raise ValueError("archive contains a forbidden generated or repository-only file")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "agent-memory.skill")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_skill.py"), str(SKILL_DIR)],
        check=True,
    )
    if args.check:
        with tempfile.TemporaryDirectory(prefix="agent-memory-package-") as temp:
            output = Path(temp) / "agent-memory.skill"
            build(output)
            validate_archive(output)
            print("package check passed")
        return 0
    build(args.output)
    validate_archive(args.output)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
