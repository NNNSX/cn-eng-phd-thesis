#!/usr/bin/env python3
"""Render selected PDF pages to PNG files in an explicitly chosen directory."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def parse_pages(value: str) -> list[int]:
    pages: set[int] = set()
    for segment in value.split(","):
        segment = segment.strip()
        if not segment:
            continue
        try:
            if "-" in segment:
                start, end = (int(item) for item in segment.split("-", 1))
                if start < 1 or end < start:
                    raise ValueError
                pages.update(range(start, end + 1))
            else:
                page = int(segment)
                if page < 1:
                    raise ValueError
                pages.add(page)
        except ValueError as exc:
            raise ValueError(f"invalid page selection: {segment}") from exc
    if not pages:
        raise ValueError("select at least one page")
    return sorted(pages)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--pages", required=True, help="Comma-separated pages and ranges, for example: 1,3-5")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory outside the thesis source tree")
    parser.add_argument("--dpi", type=int, default=180)
    parser.add_argument("--force", action="store_true", help="Allow rendering into a non-empty output directory")
    args = parser.parse_args()
    if not args.pdf.is_file() or args.pdf.suffix.lower() != ".pdf":
        print(f"ERROR: PDF does not exist: {args.pdf}", file=sys.stderr)
        return 2
    if args.dpi < 72 or args.dpi > 600:
        print("ERROR: dpi must be between 72 and 600", file=sys.stderr)
        return 2
    try:
        pages = parse_pages(args.pages)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    command = shutil.which("pdftoppm")
    if not command:
        print("UNVERIFIED: pdftoppm is unavailable; no pages were rendered", file=sys.stderr)
        return 3
    output_dir = args.output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()) and not args.force:
        print("ERROR: output directory is non-empty; use a fresh directory or --force", file=sys.stderr)
        return 2
    output_dir.mkdir(parents=True, exist_ok=True)
    rendered: list[Path] = []
    for page in pages:
        prefix = output_dir / f"{args.pdf.stem}-page-{page:04d}"
        result = subprocess.run(
            [command, "-png", "-r", str(args.dpi), "-f", str(page), "-l", str(page), str(args.pdf), str(prefix)],
            capture_output=True,
            text=True,
            check=False,
        )
        output = prefix.with_name(prefix.name + f"-{page}.png")
        if result.returncode or not output.is_file():
            print(f"ERROR: failed to render page {page}: {result.stderr.strip()}", file=sys.stderr)
            return 1
        rendered.append(output)
    print(f"RENDERED: {len(rendered)} page(s)")
    for item in rendered:
        print(item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
