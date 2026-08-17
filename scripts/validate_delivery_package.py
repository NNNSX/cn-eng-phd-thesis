#!/usr/bin/env python3
"""Validate a thesis delivery manifest without creating an archive."""

from __future__ import annotations

import argparse
import fnmatch
import sys
from pathlib import Path

import yaml


DEFAULT_BLOCKED = {".git", ".thesis-work", ".thesis-backups", "node_modules", "__pycache__"}


def load_manifest(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError("manifest must contain a YAML mapping")
    return value


def inside(root: Path, candidate: Path) -> bool:
    try:
        candidate.relative_to(root)
        return True
    except ValueError:
        return False


def should_exclude(relative: Path, patterns: list[str]) -> bool:
    rendered = relative.as_posix()
    return any(fnmatch.fnmatch(rendered, pattern) or fnmatch.fnmatch(relative.name, pattern) for pattern in patterns)


def expand(root: Path, entry: str, excludes: list[str], errors: list[str]) -> list[Path]:
    relative = Path(entry)
    if relative.is_absolute() or ".." in relative.parts:
        errors.append(f"unsafe manifest entry: {entry}")
        return []
    candidate = root / relative
    if not candidate.exists():
        errors.append(f"missing manifest entry: {entry}")
        return []
    if candidate.is_symlink():
        errors.append(f"symbolic links are not allowed: {entry}")
        return []
    candidates = [candidate] if candidate.is_file() else sorted(candidate.rglob("*"))
    files: list[Path] = []
    for path in candidates:
        if path.is_dir():
            continue
        rel = path.relative_to(root)
        if any(part in DEFAULT_BLOCKED for part in rel.parts):
            errors.append(f"blocked directory included: {rel}")
            continue
        if path.is_symlink():
            errors.append(f"symbolic links are not allowed: {rel}")
            continue
        real_path = path.resolve()
        if not inside(root, real_path):
            errors.append(f"external path is not allowed: {rel}")
            continue
        if should_exclude(rel, excludes):
            continue
        files.append(path)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Path to delivery-manifest.yaml")
    parser.add_argument("--list", action="store_true", help="Print each approved file")
    args = parser.parse_args()
    try:
        manifest = load_manifest(args.manifest)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    root_value = manifest.get("thesis_root")
    includes = manifest.get("include")
    excludes = manifest.get("exclude", [])
    if not isinstance(root_value, str) or not isinstance(includes, list) or not isinstance(excludes, list):
        print("ERROR: manifest requires thesis_root, include list, and optional exclude list", file=sys.stderr)
        return 2
    root = Path(root_value).resolve()
    if not root.is_dir():
        print(f"ERROR: thesis_root is not a directory: {root}", file=sys.stderr)
        return 2

    errors: list[str] = []
    approved: dict[Path, Path] = {}
    for entry in includes:
        if not isinstance(entry, str):
            errors.append("manifest include entries must be strings")
            continue
        for file_path in expand(root, entry, excludes, errors):
            approved[file_path.relative_to(root)] = file_path

    if errors:
        print("INVALID delivery manifest:")
        for error in sorted(set(errors)):
            print(f"- {error}")
        return 1
    if not approved:
        print("INVALID delivery manifest: no files selected")
        return 1
    if args.list:
        for relative in sorted(approved):
            print(relative.as_posix())
    print(f"VALID delivery manifest: {len(approved)} file(s) selected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
