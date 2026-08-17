#!/usr/bin/env python3
"""Create, verify, preview, and safely restore local thesis project checkpoints.

The script never talks to Git and never deletes a checkpoint.  Restore first
constructs a sibling staging directory, verifies it, and only then atomically
swaps the project directory after an explicit --confirm flag.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml


SNAPSHOT_VERSION = "1.0"
BLOCKED_PARTS = {".git", ".thesis-work", ".thesis-backups", "node_modules", "__pycache__"}
BLOCKED_NAMES = {".DS_Store"}
BUILD_SUFFIXES = {".aux", ".bbl", ".bcf", ".blg", ".fdb_latexmk", ".fls", ".log", ".out", ".run.xml", ".synctex.gz", ".toc"}
SOURCE_SUFFIXES = {
    ".tex", ".bib", ".cls", ".sty", ".bst", ".bbx", ".cbx", ".def", ".cfg",
    ".md", ".txt", ".png", ".jpg", ".jpeg", ".svg", ".eps", ".pdf", ".drawio",
    ".tikz", ".py", ".sh", ".json", ".yaml", ".yml", ".csv", ".tsv", ".dat",
}
DEFAULT_MAX_BYTES = 50 * 1024 * 1024


def error(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def snapshot_stamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def clean_label(value: str) -> str:
    rendered = "".join(char if char.isalnum() or char in {"-", "_"} else "-" for char in value).strip("-_")
    if not rendered:
        raise ValueError("label must contain at least one letter, number, hyphen, or underscore")
    return rendered[:64]


def safe_relative(value: str) -> Path:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"unsafe relative path: {value}")
    return path


def inside(root: Path, path: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def is_snapshot_candidate(relative: Path, size: int, include_large: bool) -> bool:
    if any(part in BLOCKED_PARTS for part in relative.parts) or relative.name in BLOCKED_NAMES:
        return False
    if relative.suffix.lower() in BUILD_SUFFIXES:
        return False
    if relative.suffix.lower() not in SOURCE_SUFFIXES:
        return False
    return include_large or size <= DEFAULT_MAX_BYTES


def iter_project_files(root: Path, include_large: bool) -> tuple[list[Path], list[str]]:
    files: list[Path] = []
    skipped: list[str] = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            skipped.append(f"symbolic link excluded: {path.relative_to(root)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        size = path.stat().st_size
        if is_snapshot_candidate(relative, size, include_large):
            files.append(path)
        elif relative.suffix.lower() in SOURCE_SUFFIXES and size > DEFAULT_MAX_BYTES:
            skipped.append(f"large file excluded: {relative} ({size} bytes)")
    return files, skipped


def copy_with_hash(source: Path, destination: Path) -> dict[str, object]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    destination.chmod(destination.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    return {
        "path": destination.name,  # replaced by the caller with a root-relative path
        "sha256": sha256(destination),
        "size_bytes": destination.stat().st_size,
        "file_type": source.suffix.lower().lstrip(".") or "no_extension",
    }


def git_commit(root: Path) -> str | None:
    head = root / ".git" / "HEAD"
    if not head.is_file():
        return None
    try:
        value = head.read_text(encoding="utf-8").strip()
        if not value.startswith("ref: "):
            return value if len(value) >= 7 else None
        ref = root / ".git" / value[5:]
        return ref.read_text(encoding="utf-8").strip() if ref.is_file() else None
    except OSError:
        return None


def create_snapshot(root: Path, backup_root: Path, label: str, summary: str, build_status: str, include_large: bool) -> Path:
    root = root.resolve()
    backup_root = backup_root.resolve()
    if not root.is_dir():
        raise ValueError(f"project root is not a directory: {root}")
    if inside(root, backup_root):
        raise ValueError("backup root cannot be inside the project root")
    backup_root.mkdir(parents=True, exist_ok=True)
    snapshot_id = f"{snapshot_stamp()}-{clean_label(label)}"
    snapshot_dir = backup_root / snapshot_id
    if snapshot_dir.exists():
        suffix = 2
        while (backup_root / f"{snapshot_id}-{suffix}").exists():
            suffix += 1
        snapshot_id = f"{snapshot_id}-{suffix}"
        snapshot_dir = backup_root / snapshot_id

    parent = None
    existing = sorted(path.name for path in backup_root.iterdir() if path.is_dir() and (path / "snapshot-manifest.yaml").is_file())
    if existing:
        parent = existing[-1]
    temporary = Path(tempfile.mkdtemp(prefix=f".{snapshot_id}-", dir=backup_root))
    try:
        files, skipped = iter_project_files(root, include_large)
        manifest_files: list[dict[str, object]] = []
        for source in files:
            relative = source.relative_to(root)
            destination = temporary / "files" / relative
            entry = copy_with_hash(source, destination)
            entry["path"] = relative.as_posix()
            manifest_files.append(entry)
        manifest = {
            "snapshot_version": SNAPSHOT_VERSION,
            "snapshot_id": snapshot_id,
            "parent_snapshot": parent,
            "created_at": utc_now(),
            "project_root": str(root),
            "build_status": build_status,
            "summary": summary,
            "git_commit": git_commit(root),
            "include_large_files": include_large,
            "files": manifest_files,
            "excluded": skipped,
        }
        (temporary / "snapshot-manifest.yaml").write_text(
            yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
        os.replace(temporary, snapshot_dir)
        for folder in (snapshot_dir, snapshot_dir / "files"):
            folder.chmod(folder.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
        for file_path in snapshot_dir.rglob("*"):
            if file_path.is_file() and not file_path.is_symlink():
                file_path.chmod(file_path.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
        return snapshot_dir
    except Exception:
        shutil.rmtree(temporary, ignore_errors=True)
        raise


def load_manifest(snapshot_dir: Path) -> dict:
    manifest_path = snapshot_dir / "snapshot-manifest.yaml"
    with manifest_path.open(encoding="utf-8") as handle:
        manifest = yaml.safe_load(handle)
    if not isinstance(manifest, dict) or manifest.get("snapshot_version") != SNAPSHOT_VERSION:
        raise ValueError("invalid or unsupported snapshot manifest")
    if not isinstance(manifest.get("files"), list):
        raise ValueError("snapshot manifest files must be a list")
    return manifest


def verify_snapshot(snapshot_dir: Path) -> list[str]:
    snapshot_dir = snapshot_dir.resolve()
    errors: list[str] = []
    try:
        manifest = load_manifest(snapshot_dir)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        return [str(exc)]
    seen: set[str] = set()
    for index, entry in enumerate(manifest["files"], start=1):
        if not isinstance(entry, dict):
            errors.append(f"files[{index}] must be a mapping")
            continue
        try:
            relative = safe_relative(str(entry["path"]))
        except (KeyError, ValueError) as exc:
            errors.append(f"files[{index}]: {exc}")
            continue
        rendered = relative.as_posix()
        if rendered in seen:
            errors.append(f"duplicate path: {rendered}")
            continue
        seen.add(rendered)
        source = snapshot_dir / "files" / relative
        if source.is_symlink() or not source.is_file():
            errors.append(f"missing or linked snapshot file: {rendered}")
            continue
        if source.stat().st_size != entry.get("size_bytes"):
            errors.append(f"size mismatch: {rendered}")
        if sha256(source) != entry.get("sha256"):
            errors.append(f"hash mismatch: {rendered}")
    return errors


def selected_entries(manifest: dict, paths: list[str]) -> list[dict]:
    requested = [safe_relative(path) for path in paths]
    chosen: list[dict] = []
    for entry in manifest["files"]:
        relative = safe_relative(str(entry["path"]))
        if not requested or any(relative == item or item in relative.parents for item in requested):
            chosen.append(entry)
    return chosen


def preview(root: Path, snapshot_dir: Path, paths: list[str]) -> tuple[list[str], list[str], list[str]]:
    manifest = load_manifest(snapshot_dir)
    entries = selected_entries(manifest, paths)
    snapshot_paths = {safe_relative(str(entry["path"])) for entry in entries}
    changed: list[str] = []
    added: list[str] = []
    for entry in entries:
        relative = safe_relative(str(entry["path"]))
        current = root / relative
        if current.is_symlink():
            changed.append(relative.as_posix())
        elif not current.exists():
            added.append(relative.as_posix())
        elif current.is_file() and sha256(current) != entry["sha256"]:
            changed.append(relative.as_posix())
        elif not current.is_file():
            changed.append(relative.as_posix())
    return changed, added, sorted(path.as_posix() for path in snapshot_paths)


def print_preview(root: Path, snapshot_dir: Path, paths: list[str]) -> int:
    errors = verify_snapshot(snapshot_dir)
    if errors:
        print("INVALID snapshot:")
        for item in errors:
            print(f"- {item}")
        return 1
    try:
        changed, added, selected = preview(root, snapshot_dir, paths)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        error(str(exc))
        return 2
    print(f"RESTORE PREVIEW: {len(selected)} snapshot file(s) selected")
    print(f"WOULD OVERWRITE: {len(changed)}")
    for item in changed:
        print(f"- {item}")
    print(f"WOULD ADD: {len(added)}")
    for item in added:
        print(f"+ {item}")
    print("CURRENT FILES NOT IN THE SELECTED SNAPSHOT SET ARE RETAINED")
    return 0


def copy_project_to_stage(root: Path, stage: Path) -> None:
    links = [path.relative_to(root) for path in root.rglob("*") if path.is_symlink()]
    if links:
        rendered = ", ".join(item.as_posix() for item in links[:5])
        raise ValueError(f"restore requires a project without symbolic links; found: {rendered}")
    # Preserve every current project file in staging. Snapshot contents then
    # replace only the approved scope, so caches and unselected local inputs
    # are not silently discarded by a rollback.
    shutil.copytree(root, stage, symlinks=False, copy_function=shutil.copy2)


def make_user_writable(path: Path) -> None:
    """Restore the owner's write bit after copying an intentionally read-only snapshot."""
    path.chmod(path.stat().st_mode | stat.S_IWUSR)


def removable_error_handler(function: object, path: str, exc_info: object) -> None:
    """Allow an explicitly confirmed deletion of a read-only local checkpoint."""
    target = Path(path)
    target.parent.chmod(target.parent.stat().st_mode | stat.S_IWUSR | stat.S_IXUSR)
    if target.exists() and not target.is_symlink():
        target.chmod(target.stat().st_mode | stat.S_IWUSR | stat.S_IXUSR)
    function(path)  # type: ignore[operator]


def snapshot_child(backup_root: Path, snapshot_id: str) -> Path:
    if Path(snapshot_id).name != snapshot_id or snapshot_id in {".", ".."}:
        raise ValueError("snapshot_id must name one direct child of the backup root")
    candidate = backup_root.resolve() / snapshot_id
    if not candidate.is_dir() or candidate.is_symlink() or not inside(backup_root.resolve(), candidate.resolve()):
        raise ValueError(f"snapshot does not exist or is unsafe: {snapshot_id}")
    return candidate


def list_snapshots(backup_root: Path) -> list[tuple[str, int, str]]:
    if not backup_root.is_dir():
        raise ValueError(f"backup root is not a directory: {backup_root}")
    snapshots: list[tuple[str, int, str]] = []
    for path in sorted(backup_root.iterdir()):
        if path.is_symlink() or not path.is_dir() or not (path / "snapshot-manifest.yaml").is_file():
            continue
        try:
            manifest = load_manifest(path)
            created = str(manifest.get("created_at", "unknown"))
        except (OSError, ValueError, yaml.YAMLError):
            created = "invalid-manifest"
        size = sum(item.stat().st_size for item in path.rglob("*") if item.is_file() and not item.is_symlink())
        snapshots.append((path.name, size, created))
    return snapshots


def restore(root: Path, snapshot_dir: Path, backup_root: Path, paths: list[str], label: str) -> Path:
    root = root.resolve()
    snapshot_dir = snapshot_dir.resolve()
    backup_root = backup_root.resolve()
    errors = verify_snapshot(snapshot_dir)
    if errors:
        raise ValueError("snapshot verification failed: " + "; ".join(errors))
    manifest = load_manifest(snapshot_dir)
    entries = selected_entries(manifest, paths)
    if not entries:
        raise ValueError("no snapshot files match the requested restore paths")
    before = create_snapshot(root, backup_root, f"before-restore-{label}", "Automatic checkpoint before restore.", "not_run", False)
    stage = Path(tempfile.mkdtemp(prefix=f".{root.name}-restore-", dir=root.parent))
    shutil.rmtree(stage)
    old_root = root.parent / f".{root.name}-restore-original-{snapshot_stamp()}"
    try:
        copy_project_to_stage(root, stage)
        for entry in entries:
            relative = safe_relative(str(entry["path"]))
            source = snapshot_dir / "files" / relative
            destination = stage / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            make_user_writable(destination)
        # A second verification catches staging/copy failures before any rename.
        for entry in entries:
            relative = safe_relative(str(entry["path"]))
            staged = stage / relative
            if not staged.is_file() or sha256(staged) != entry["sha256"]:
                raise ValueError(f"staged restore verification failed: {relative}")
        os.replace(root, old_root)
        try:
            os.replace(stage, root)
        except OSError:
            os.replace(old_root, root)
            raise
        return before
    except Exception:
        if stage.exists():
            shutil.rmtree(stage, ignore_errors=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    create = subparsers.add_parser("create", help="Create a timestamped local checkpoint")
    create.add_argument("project_root", type=Path)
    create.add_argument("--backup-root", type=Path, required=True)
    create.add_argument("--label", required=True)
    create.add_argument("--summary", default="User-approved checkpoint.")
    create.add_argument("--build-status", choices=["not_run", "passed", "failed", "unverified"], default="not_run")
    create.add_argument("--include-large", action="store_true")
    verify = subparsers.add_parser("verify", help="Verify hashes and paths in a checkpoint")
    verify.add_argument("snapshot_dir", type=Path)
    list_parser = subparsers.add_parser("list", help="List checkpoint sizes without changing files")
    list_parser.add_argument("backup_root", type=Path)
    remove_parser = subparsers.add_parser("remove", help="Remove one checkpoint after explicit confirmation")
    remove_parser.add_argument("backup_root", type=Path)
    remove_parser.add_argument("snapshot_id")
    remove_parser.add_argument("--confirm", action="store_true", help="Required: remove the named checkpoint")
    preview_parser = subparsers.add_parser("preview-restore", help="Preview a restore without changing files")
    preview_parser.add_argument("project_root", type=Path)
    preview_parser.add_argument("snapshot_dir", type=Path)
    preview_parser.add_argument("--path", action="append", default=[], help="File or directory relative to project root; repeatable")
    apply_parser = subparsers.add_parser("restore", help="Restore after explicit confirmation")
    apply_parser.add_argument("project_root", type=Path)
    apply_parser.add_argument("snapshot_dir", type=Path)
    apply_parser.add_argument("--backup-root", type=Path, required=True)
    apply_parser.add_argument("--path", action="append", default=[], help="File or directory relative to project root; repeatable")
    apply_parser.add_argument("--label", default="manual")
    apply_parser.add_argument("--confirm", action="store_true", help="Required: perform the directory swap")
    args = parser.parse_args()
    try:
        if args.command == "create":
            snapshot = create_snapshot(args.project_root, args.backup_root, args.label, args.summary, args.build_status, args.include_large)
            print(f"CREATED snapshot: {snapshot}")
            return 0
        if args.command == "verify":
            errors = verify_snapshot(args.snapshot_dir)
            if errors:
                print("INVALID snapshot:")
                for item in errors:
                    print(f"- {item}")
                return 1
            print("VALID snapshot")
            return 0
        if args.command == "list":
            snapshots = list_snapshots(args.backup_root.resolve())
            print(f"SNAPSHOTS: {len(snapshots)}")
            for snapshot_id, size, created in snapshots:
                print(f"- {snapshot_id}\t{size}\t{created}")
            return 0
        if args.command == "remove":
            if not args.confirm:
                error("remove requires --confirm; use list first")
                return 2
            snapshot = snapshot_child(args.backup_root, args.snapshot_id)
            shutil.rmtree(snapshot, onerror=removable_error_handler)
            print(f"REMOVED snapshot: {snapshot.name}")
            return 0
        if args.command == "preview-restore":
            if not args.project_root.is_dir():
                raise ValueError(f"project root is not a directory: {args.project_root}")
            return print_preview(args.project_root.resolve(), args.snapshot_dir.resolve(), args.path)
        if not args.confirm:
            error("restore requires --confirm; use preview-restore first")
            return 2
        if not args.project_root.is_dir():
            raise ValueError(f"project root is not a directory: {args.project_root}")
        before = restore(args.project_root, args.snapshot_dir, args.backup_root, args.path, clean_label(args.label))
        print(f"RESTORED successfully; pre-restore snapshot: {before}")
        print("The original project directory was retained beside the restored project for manual inspection.")
        return 0
    except (OSError, ValueError, yaml.YAMLError) as exc:
        error(str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
