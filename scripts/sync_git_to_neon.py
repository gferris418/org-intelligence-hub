#!/usr/bin/env python3
"""Skeleton: one-way Git → Neon sync for Git-authoritative classes.

Status: proposed skeleton only. Not activated.
Requires owner-approved decision before any non-dry-run production use.

Principles:
- Git is sole source of truth for the classes in catalog/sync-manifest.yaml.
- Idempotent upsert by canonical ID.
- Fail-closed on schema mismatch or unresolved references.
- Dry-run by default.
- Uses env:DB_PRIMARY_URL and a login that respects RLS (oih_owner).
"""

import argparse
import os
import sys
from pathlib import Path

# TODO: import yaml, psycopg, or use stdlib + subprocess for psql if preferred.
# Keep dependencies minimal and pinned (see PHA-62).


def load_manifest(manifest_path: Path) -> dict:
    """Load catalog/sync-manifest.yaml."""
    # TODO: implement YAML load
    raise NotImplementedError("Manifest loading not yet implemented")


def dry_run(manifest: dict, repo_root: Path) -> int:
    """Print what would be upserted; return 0 if clean, non-zero on validation failure."""
    print("DRY-RUN: would sync the following classes (no writes):")
    for cls in manifest.get("sync_classes", []):
        print(f"  - {cls['class_id']}: {cls['source']} → {cls['target_table']}")
    print("DRY-RUN complete. No changes made.")
    return 0


def execute_sync(manifest: dict, repo_root: Path, dry_run_flag: bool) -> int:
    """Perform (or simulate) the sync. Fail-closed."""
    if dry_run_flag:
        return dry_run(manifest, repo_root)

    # Production path — not implemented in skeleton.
    print("ERROR: production sync is not implemented in this skeleton.")
    print("An owner-approved decision is required before enabling writes.")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Git → Neon one-way sync (skeleton)")
    parser.add_argument("--manifest", default="catalog/sync-manifest.yaml")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--dry-run", action="store_true", default=True,
                        help="Dry-run (default). Pass --no-dry-run to attempt writes (not implemented).")
    parser.add_argument("--no-dry-run", action="store_false", dest="dry_run")
    args = parser.parse_args()

    if not os.getenv("DB_PRIMARY_URL") and not args.dry_run:
        print("ERROR: DB_PRIMARY_URL is required for non-dry-run.", file=sys.stderr)
        return 1

    try:
        manifest = load_manifest(Path(args.manifest))
        return execute_sync(manifest, Path(args.repo_root), args.dry_run)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
