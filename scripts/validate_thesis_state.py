#!/usr/bin/env python3
"""Validate the structured state for a Chinese engineering PhD thesis project."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml


def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return value


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def require_fields(errors: list[str], item: dict, fields: list[str], label: str) -> None:
    for field in fields:
        if field not in item or item[field] in (None, ""):
            fail(errors, f"{label}: missing required field '{field}'")


def validate_enum(errors: list[str], value: object, allowed: list[str], label: str) -> None:
    if value not in allowed:
        fail(errors, f"{label}: invalid value '{value}', expected one of {', '.join(allowed)}")


def validate_collection(
    state: dict,
    schema: dict,
    collection: str,
    id_field: str,
    enum_fields: dict[str, str],
    errors: list[str],
) -> dict[str, dict]:
    values = state.get(collection, [])
    if not isinstance(values, list):
        fail(errors, f"{collection} must be a list")
        return {}

    found: dict[str, dict] = {}
    for index, item in enumerate(values, start=1):
        label = f"{collection}[{index}]"
        if not isinstance(item, dict):
            fail(errors, f"{label} must be a mapping")
            continue
        require_fields(errors, item, schema["required"].get(collection.rstrip("s"), []), label)
        identifier = item.get(id_field)
        if not isinstance(identifier, str) or not identifier:
            continue
        if identifier in found:
            fail(errors, f"{label}: duplicate {id_field} '{identifier}'")
        found[identifier] = item
        for field, enum_name in enum_fields.items():
            if field in item:
                validate_enum(errors, item[field], schema["enums"][enum_name], f"{label}.{field}")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", type=Path, help="Path to thesis-state.yaml")
    parser.add_argument(
        "--schema",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "assets" / "thesis-state-schema.yaml",
        help="Path to thesis-state-schema.yaml",
    )
    parser.add_argument("--strict", action="store_true", help="Reject non-clear core claims")
    args = parser.parse_args()

    try:
        state = load_yaml(args.state)
        schema = load_yaml(args.schema)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    if state.get("schema_version") != schema.get("schema_version"):
        fail(errors, "schema_version does not match the installed schema")

    project = state.get("project")
    if not isinstance(project, dict):
        fail(errors, "project must be a mapping")
    else:
        require_fields(errors, project, schema["required"]["project"], "project")
        if "stage" in project:
            validate_enum(errors, project["stage"], schema["enums"]["project_stage"], "project.stage")

    sources = validate_collection(
        state,
        schema,
        "sources",
        "source_id",
        {"maturity": "source_maturity", "reuse_status": "reuse_status"},
        errors,
    )
    claims = validate_collection(
        state,
        schema,
        "claims",
        "claim_id",
        {"evidence_strength": "claim_evidence_strength", "conflict_status": "claim_conflict_status"},
        errors,
    )
    experiments = validate_collection(state, schema, "experiments", "experiment_id", {}, errors)
    figures = validate_collection(
        state,
        schema,
        "figures",
        "figure_id",
        {"visual_verification_status": "visual_verification_status"},
        errors,
    )
    validate_collection(
        state,
        schema,
        "review_items",
        "review_id",
        {"severity": "review_severity"},
        errors,
    )

    source_versions = {
        f"{source_id}:{item.get('version_id')}"
        for source_id, item in sources.items()
        if item.get("version_id")
    }
    for claim_id, claim in claims.items():
        active = claim.get("active_source_version")
        if active and active not in source_versions:
            fail(errors, f"claim '{claim_id}': active_source_version '{active}' does not exist")
        if args.strict and claim.get("conflict_status") != "clear":
            fail(errors, f"claim '{claim_id}': conflict_status must be clear in strict mode")
        if args.strict and claim.get("evidence_strength") in {"preliminary", "unverified"}:
            fail(errors, f"claim '{claim_id}': evidence strength is insufficient in strict mode")
        if args.strict and active in source_versions:
            source_id = active.split(":", 1)[0]
            reuse_status = sources[source_id].get("reuse_status")
            if reuse_status in {"pending", "prohibited"}:
                fail(errors, f"claim '{claim_id}': active source reuse_status '{reuse_status}' blocks strict mode")

    for experiment_id, experiment in experiments.items():
        source_version = experiment.get("source_version")
        if source_version and source_version not in source_versions:
            fail(errors, f"experiment '{experiment_id}': source_version '{source_version}' does not exist")
    for figure_id, figure in figures.items():
        source_version = figure.get("source_version")
        if source_version and source_version not in source_versions:
            fail(errors, f"figure '{figure_id}': source_version '{source_version}' does not exist")
        claim_id = figure.get("claim_id")
        if claim_id and claim_id not in claims:
            fail(errors, f"figure '{figure_id}': claim_id '{claim_id}' does not exist")
        if args.strict and figure.get("visual_verification_status") != "verified":
            fail(errors, f"figure '{figure_id}': visual verification must be verified in strict mode")

    if errors:
        print("INVALID thesis state:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("VALID thesis state")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
