#!/usr/bin/env python3
"""Run mandatory non-destructive checks before a thesis delivery is marked ready."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parent


def run_gate(name: str, script: str, arguments: list[str]) -> int:
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / script), *arguments],
        text=True,
        capture_output=True,
        check=False,
    )
    print(f"\n[{name}] exit={result.returncode}")
    if result.stdout:
        print(result.stdout.rstrip())
    if result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr)
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True, help="thesis-state.yaml")
    parser.add_argument("--manifest", type=Path, required=True, help="delivery-manifest.yaml")
    parser.add_argument("--hygiene-target", type=Path, required=True, help="Approved thesis files or thesis root")
    parser.add_argument("--build-log", type=Path, required=True, help="Latest LaTeX build log")
    parser.add_argument("--snapshot", type=Path, required=True, help="Checkpoint used for the delivery decision")
    args = parser.parse_args()
    checks = [
        ("EVIDENCE", "validate_thesis_state.py", [str(args.state), "--strict"]),
        ("MANIFEST", "validate_delivery_package.py", [str(args.manifest)]),
        ("HYGIENE", "scan_delivery_hygiene.py", [str(args.hygiene_target)]),
        ("BUILD", "summarize_latex_build.py", [str(args.build_log), "--strict"]),
        ("SNAPSHOT", "snapshot_project.py", ["verify", str(args.snapshot)]),
    ]
    results = {name: run_gate(name, script, arguments) for name, script, arguments in checks}
    failed = [name for name, status in results.items() if status not in {0, 3}]
    unverified = [name for name, status in results.items() if status == 3]
    if failed:
        print(f"DELIVERY_BLOCKED: {', '.join(failed)}")
        return 1
    if unverified:
        print(f"DELIVERY_UNVERIFIED: {', '.join(unverified)}; candidate package only, not delivery-ready")
        return 3
    print("DELIVERY_GATE_PASSED: deterministic checks passed; visual and institutional checks remain human-confirmed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
