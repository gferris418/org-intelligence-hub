#!/usr/bin/env python3
"""One-way Git → Neon sync for Git-authoritative classes.

Status: dry-run functional; production writes disabled.
Owner approved the skeleton design (2026-12-25). Production writes still require
an explicit DEC-* decision and are not implemented.

Principles:
- Git is sole source of truth for the classes in catalog/sync-manifest.yaml.
- Idempotent upsert by canonical ID.
- Fail-closed on schema mismatch or unresolved references.
- Dry-run by default (and currently the only supported mode).
- Uses env:DB_PRIMARY_URL and a login that respects RLS (oih_owner).
"""

import argparse
import os
import sys
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None  # type: ignore


def load_manifest(manifest_path: Path) -> dict:
    """Load catalog/sync-manifest.yaml."""
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    if yaml is None:
        raise RuntimeError(
            "PyYAML is required for dry-run. Install with: pip install pyyaml"
        )
    with manifest_path.open() as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict) or "sync_classes" not in data:
        raise ValueError("Invalid manifest: missing sync_classes")
    return data


def count_source_files(repo_root: Path, source_pattern: str) -> int:
    """Rough count of matching files for the dry-run report."""
    # Very simple glob handling for the patterns used in the manifest.
    if source_pattern.endswith("*.yaml"):
        parent = repo_root / source_pattern.replace("*.yaml", "").rstrip("/")
        return len(list(parent.glob("*.yaml"))) if parent.is_dir() else 0
    if source_pattern.endswith("*.md"):
        parent = repo_root / source_pattern.replace("*.md", "").rstrip("/")
        return len(list(parent.glob("*.md"))) if parent.is_dir() else 0
    path = repo_root / source_pattern
    return 1 if path.is_file() else 0


def dry_run(manifest: dict, repo_root: Path) -> int:
    """Print what would be upserted; return 0 if clean."""
    print("DRY-RUN: Git → Neon sync plan (no writes performed)")
    print(f"Manifest status: {manifest.get('status', 'unknown')}")
    print(f"Repo root: {repo_root.resolve()}")
    print()
    total = 0
    for cls in manifest.get("sync_classes", []):
        src = cls.get("source", "")
        count = count_source_files(repo_root, src)
        total += count
        print(
            f"  - {cls['class_id']:16}  {src}  →  {cls['target_table']:20}  "
            f"(key={cls.get('key')}, files≈{count})"
        )
    print()
    print(f"DRY-RUN complete. {total} source file(s) would be considered. No changes made.")
    print("Production writes are disabled pending an explicit owner-approved DEC-*.")
    return 0


def execute_sync(manifest: dict, repo_root: Path, dry_run_flag: bool) -> int:
    """Perform (or simulate) the sync. Fail-closed."""
    if dry_run_flag:
        return dry_run(manifest, repo_root)

    # Production path remains disabled.
    print("ERROR: production sync is not enabled.")
    print("An owner-approved DEC-* decision is required before any writes.")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Git → Neon one-way sync (dry-run functional; writes disabled)"
    )
    parser.add_argument("--manifest", default="catalog/sync-manifest.yaml")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Dry-run (default and currently the only supported mode).",
    )
    parser.add_argument("--no-dry-run", action="store_false", dest="dry_run")
    args = parser.parse_args()

    if not args.dry_run:
        print("ERROR: --no-dry-run is not permitted; production writes are disabled.", file=sys.stderr)
        return 1

    try:
        manifest = load_manifest(Path(args.manifest))
        return execute_sync(manifest, Path(args.repo_root), True)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
