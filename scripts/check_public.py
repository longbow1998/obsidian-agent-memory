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
# Private names (vault folders, internal hosts) stay out of the repository:
# list them one per line in the untracked file below.
LOCAL_TERMS_FILE = ROOT / ".public-check-terms"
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


def local_terms() -> tuple[str, ...]:
    if not LOCAL_TERMS_FILE.is_file():
        return ()
    lines = LOCAL_TERMS_FILE.read_text(encoding="utf-8").splitlines()
    return tuple(line.strip() for line in lines if line.strip() and not line.startswith("#"))


def main() -> int:
    errors: list[str] = []
    markers = FORBIDDEN_TEXT + local_terms()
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
        for index, marker in enumerate(markers):
            if marker in text:
                label = repr(marker) if index < len(FORBIDDEN_TEXT) else "a term from .public-check-terms"
                errors.append(f"private/local marker {label} in {relative}")
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"public tree check passed: {len(publishable_files())} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
