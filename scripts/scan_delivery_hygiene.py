#!/usr/bin/env python3
"""Scan candidate thesis files for prohibited writing-process traces."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml


ALLOWED_RESEARCH_CONTEXTS = {"language_generation_or_dialogue"}
EXCEPTION_ELIGIBLE_PATTERN_IDS = {"chat_transcript", "writing_assistance"}


@dataclass(frozen=True)
class Finding:
    path: Path
    pattern_id: str
    line: int
    excerpt: str


def load_mapping(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return value


def pdf_text(path: Path) -> str:
    try:
        result = subprocess.run(
            ["pdftotext", str(path), "-"],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def pdf_metadata(path: Path) -> str:
    try:
        result = subprocess.run(
            ["pdfinfo", str(path)], check=True, capture_output=True, text=True
        )
        return result.stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def text_for(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def is_exception(pattern_id: str, match: re.Match[str], path: Path, exceptions: list[dict]) -> bool:
    for exception in exceptions:
        regex = exception.get("regex")
        glob = exception.get("path_glob", "*")
        pattern_ids = exception.get("pattern_ids", [])
        if pattern_id in pattern_ids and isinstance(regex, str) and path.match(glob) and re.search(regex, match.group(0), re.IGNORECASE):
            return True
    return False


def validate_research_contexts(value: object) -> set[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError("project_research_contexts must be a list of strings")
    contexts = set(value)
    unknown = contexts - ALLOWED_RESEARCH_CONTEXTS
    if unknown:
        raise ValueError(f"unknown project research context(s): {', '.join(sorted(unknown))}")
    return contexts


def validate_exceptions(value: object, contexts: set[str]) -> list[dict]:
    if not isinstance(value, list):
        raise ValueError("academic_exceptions must be a list")
    validated: list[dict] = []
    for index, exception in enumerate(value, start=1):
        label = f"academic_exceptions[{index}]"
        if not isinstance(exception, dict):
            raise ValueError(f"{label} must be a mapping")
        for field in ("path_glob", "regex", "reason", "research_context"):
            if not isinstance(exception.get(field), str) or not exception[field].strip():
                raise ValueError(f"{label}.{field} must be a non-empty string")
        context = exception["research_context"]
        if context not in ALLOWED_RESEARCH_CONTEXTS or context not in contexts:
            raise ValueError(f"{label}.research_context must be explicitly declared by the project")
        pattern_ids = exception.get("pattern_ids")
        if not isinstance(pattern_ids, list) or not pattern_ids or not all(isinstance(item, str) for item in pattern_ids):
            raise ValueError(f"{label}.pattern_ids must be a non-empty list of strings")
        forbidden = set(pattern_ids) - EXCEPTION_ELIGIBLE_PATTERN_IDS
        if forbidden:
            raise ValueError(f"{label}.pattern_ids cannot except: {', '.join(sorted(forbidden))}")
        try:
            re.compile(exception["regex"], re.IGNORECASE)
        except re.error as exc:
            raise ValueError(f"{label}.regex is invalid: {exc}") from exc
        validated.append(exception)
    return validated


def candidate_files(target: Path, policy: dict) -> list[Path]:
    extensions = {item.lower() for item in policy.get("scan_extensions", [])}
    blocked = set(policy.get("blocked_directories", []))
    if target.is_file():
        return [target]
    result: list[Path] = []
    for path in target.rglob("*"):
        if any(part in blocked for part in path.parts):
            continue
        if path.is_file() and not path.is_symlink() and path.suffix.lower() in extensions:
            result.append(path)
    return sorted(result)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="File or directory to scan")
    parser.add_argument(
        "--policy",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "assets" / "output-hygiene-policy.yaml",
    )
    args = parser.parse_args()
    try:
        policy = load_mapping(args.policy)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if not args.target.exists():
        print(f"ERROR: target does not exist: {args.target}", file=sys.stderr)
        return 2

    patterns = []
    for item in policy.get("prohibited_patterns", []):
        try:
            patterns.append((item["id"], re.compile(item["regex"], re.IGNORECASE)))
        except (KeyError, re.error) as exc:
            print(f"ERROR: invalid policy pattern: {exc}", file=sys.stderr)
            return 2
    try:
        contexts = validate_research_contexts(policy.get("project_research_contexts", []))
        exceptions = validate_exceptions(policy.get("academic_exceptions", []), contexts)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    findings: list[Finding] = []
    unverified_pdf: list[Path] = []

    for path in candidate_files(args.target, policy):
        try:
            if path.suffix.lower() == ".pdf":
                visible_text = pdf_text(path)
                text = visible_text + "\n" + pdf_metadata(path)
                if not visible_text:
                    unverified_pdf.append(path)
            else:
                text = text_for(path)
        except OSError as exc:
            print(f"ERROR: cannot read {path}: {exc}", file=sys.stderr)
            return 2
        for pattern_id, regex in patterns:
            for match in regex.finditer(text):
                if is_exception(pattern_id, match, path, exceptions):
                    continue
                line = text.count("\n", 0, match.start()) + 1
                excerpt = text[max(0, match.start() - 48) : match.end() + 48].replace("\n", " ")
                findings.append(Finding(path, pattern_id, line, excerpt))

    for path in unverified_pdf:
        print(f"UNVERIFIED PDF: {path} (pdftotext unavailable or extraction failed)")
    for finding in findings:
        print(f"HIT {finding.path}:{finding.line} [{finding.pattern_id}] {finding.excerpt}")

    if findings:
        print(f"FAILED: {len(findings)} hygiene hit(s)")
        return 1
    if unverified_pdf:
        print("UNVERIFIED: no policy hits found, but one or more PDFs could not be scanned")
        return 3
    print("PASSED: no hygiene hits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
