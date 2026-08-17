#!/usr/bin/env python3
"""Summarize common blocking signals in a LaTeX build log without modifying it."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


PATTERNS = {
    "errors": re.compile(r"^! (.+)$", re.MULTILINE),
    "missing_files": re.compile(r"LaTeX Error: File [`']?([^`' ]+)[`']? not found"),
    "undefined_references": re.compile(r"LaTeX Warning: Reference [`']?([^`']+)[`']? .*undefined"),
    "undefined_citations": re.compile(r"LaTeX Warning: Citation [`']?([^`']+)[`']? .*undefined"),
    "duplicate_labels": re.compile(r"Label [`']?([^`']+)[`']? multiply defined"),
    "overfull_boxes": re.compile(r"Overfull \\[hv]box \(([^)]*)\)"),
    "bibliography_warnings": re.compile(r"(?:BibTeX|Biber).*?(?:WARN|Warning|ERROR).*|^(?:Warning--|ERROR - |I couldn't open database file).*?$", re.IGNORECASE | re.MULTILINE),
}


def report(label: str, values: list[str]) -> None:
    unique = list(dict.fromkeys(item.strip() for item in values if item.strip()))
    print(f"{label}: {len(unique)}")
    for value in unique[:20]:
        print(f"- {value}")
    if len(unique) > 20:
        print(f"- ... {len(unique) - 20} additional item(s)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path, help="LaTeX log and optional BibTeX/Biber logs")
    parser.add_argument("--strict", action="store_true", help="Reject unresolved references, citations, duplicate labels, and bibliography warnings")
    args = parser.parse_args()
    paths: list[Path] = []
    for path in args.logs:
        if not path.is_file():
            print(f"ERROR: log does not exist: {path}", file=sys.stderr)
            return 2
        paths.append(path)
        companion = path.with_suffix(".blg")
        if path.suffix.lower() == ".log" and companion.is_file() and companion not in paths:
            paths.append(companion)
    text = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in paths)
    findings = {label: regex.findall(text) for label, regex in PATTERNS.items()}
    for label, values in findings.items():
        rendered = [item if isinstance(item, str) else " ".join(item) for item in values]
        report(label.upper(), rendered)
    blocking = len(findings["errors"]) + len(findings["missing_files"])
    unresolved = len(findings["undefined_references"]) + len(findings["undefined_citations"]) + len(findings["duplicate_labels"])
    strict_blocking = unresolved + len(findings["bibliography_warnings"])
    warning_count = unresolved + len(findings["bibliography_warnings"]) + len(findings["overfull_boxes"])
    print(f"BUILD_STATUS: {'failed' if blocking else 'warnings' if warning_count else 'passed'}")
    return 1 if blocking or (args.strict and strict_blocking) else 0


if __name__ == "__main__":
    raise SystemExit(main())
