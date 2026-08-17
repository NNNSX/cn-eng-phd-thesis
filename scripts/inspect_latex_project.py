#!/usr/bin/env python3
"""Read-only structural diagnosis for a LaTeX thesis project."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


INPUT_RE = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")
BIB_RE = re.compile(r"\\(?:bibliography|addbibresource)\s*\{([^}]+)\}")
GRAPHICS_RE = re.compile(r"\\graphicspath\s*\{(.+)\}")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def strip_tex_comments(text: str) -> str:
    lines: list[str] = []
    for line in text.splitlines():
        for index, character in enumerate(line):
            if character != "%":
                continue
            escapes = 0
            cursor = index - 1
            while cursor >= 0 and line[cursor] == "\\":
                escapes += 1
                cursor -= 1
            if escapes % 2 == 0:
                line = line[:index]
                break
        lines.append(line)
    return "\n".join(lines)


def resolve_tex(root: Path, reference: str) -> Path:
    path = root / reference
    return path if path.suffix else path.with_suffix(".tex")


def choose_main(root: Path, supplied: str | None) -> Path:
    if supplied:
        candidate = resolve_tex(root, supplied)
        if not candidate.is_file():
            raise ValueError(f"main TeX file does not exist: {candidate.relative_to(root)}")
        return candidate
    candidates = [path for path in root.rglob("*.tex") if not path.is_symlink() and "\\documentclass" in strip_tex_comments(read(path))]
    if len(candidates) == 1:
        return candidates[0]
    if not candidates:
        raise ValueError("no TeX file containing \\documentclass was found; pass --main")
    rendered = ", ".join(path.relative_to(root).as_posix() for path in sorted(candidates))
    raise ValueError(f"multiple possible main TeX files found; pass --main: {rendered}")


def output(label: str, values: list[str]) -> None:
    print(f"{label}: {len(values)}")
    for value in values:
        print(f"- {value}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--main", help="Main TeX path relative to project root")
    args = parser.parse_args()
    root = args.project_root.resolve()
    if not root.is_dir():
        print(f"ERROR: project root is not a directory: {root}", file=sys.stderr)
        return 2
    try:
        main_tex = choose_main(root, args.main)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    visited: set[Path] = set()
    pending = [main_tex]
    missing_inputs: list[str] = []
    bibliography: set[str] = set()
    graphics_paths: set[str] = set()
    uses_biber = False
    uses_bibtex = False
    engine_markers: set[str] = set()
    while pending:
        path = pending.pop()
        if path in visited:
            continue
        visited.add(path)
        text = strip_tex_comments(read(path))
        relative_parent = path.parent.relative_to(root)
        if "\\addbibresource" in text or "\\usepackage{biblatex}" in text:
            uses_biber = True
        if "\\bibliography" in text:
            uses_bibtex = True
        for marker, engine in (("fontspec", "xelatex-or-lualatex"), ("xeCJK", "xelatex"), ("luatex", "lualatex")):
            if marker in text:
                engine_markers.add(engine)
        for match in INPUT_RE.finditer(text):
            child = resolve_tex(path.parent, match.group(1))
            if child.is_file() and child.resolve().is_relative_to(root):
                pending.append(child.resolve())
            else:
                missing_inputs.append((relative_parent / match.group(1)).as_posix())
        for match in BIB_RE.finditer(text):
            reference = match.group(1)
            candidate = (path.parent / reference).with_suffix(".bib") if not reference.endswith(".bib") else path.parent / reference
            bibliography.add(candidate.relative_to(root).as_posix() if candidate.is_relative_to(root) else reference)
        for match in GRAPHICS_RE.finditer(text):
            graphics_paths.add(match.group(1).strip())

    print(f"MAIN_TEX: {main_tex.relative_to(root).as_posix()}")
    print(f"BIBLIOGRAPHY_ENGINE: {'biber' if uses_biber else 'bibtex' if uses_bibtex else 'not_detected'}")
    print(f"ENGINE_HINT: {', '.join(sorted(engine_markers)) if engine_markers else 'not_detected'}")
    output("INCLUDED_TEX", [path.relative_to(root).as_posix() for path in sorted(visited)])
    output("BIBLIOGRAPHY_FILES", sorted(bibliography))
    output("GRAPHICS_PATHS", sorted(graphics_paths))
    output("MISSING_INPUTS", sorted(set(missing_inputs)))
    return 1 if missing_inputs else 0


if __name__ == "__main__":
    raise SystemExit(main())
