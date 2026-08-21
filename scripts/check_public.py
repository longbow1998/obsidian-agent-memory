#!/usr/bin/env python3
"""Fail when the publishable tree contains common private/local artifacts."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_TEXT = (
    "/" + "Users" + "/",
    "C:\\" + "Users\\",
    "/" + "home" + "/",
    "-----BEGIN " + "PRIVATE KEY-----",
    "-----BEGIN OPENSSH " + "PRIVATE KEY-----",
    "-----BEGIN RSA " + "PRIVATE KEY-----",
)
FORBIDDEN_SUFFIXES = {".sqlite", ".sqlite3", ".db", ".pem", ".key"}
FORBIDDEN_NAMES = {".env", ".DS_Store"}


def publishable_files() -> list[Path]:
    result = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=True,
    )
    return [ROOT / line for line in result.stdout.splitlines() if line]


def main() -> int:
    errors: list[str] = []
    for path in publishable_files():
        relative = path.relative_to(ROOT)
        if not path.is_file():
            continue
        if path.name in FORBIDDEN_NAMES or path.suffix.lower() in FORBIDDEN_SUFFIXES:
            errors.append(f"forbidden artifact: {relative}")
            continue
        raw = path.read_bytes()
        if b"\x00" in raw:
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for marker in FORBIDDEN_TEXT:
            if marker in text:
                errors.append(f"private/local marker {marker!r} in {relative}")
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"public tree check passed: {len(publishable_files())} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
