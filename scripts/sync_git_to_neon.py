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
import re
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
    with manifest_path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    validate_manifest(data)
    return data


def validate_pattern(pattern):
    """Accept only relative POSIX paths with simple, nonrecursive * globs."""
    if not isinstance(pattern, str) or not pattern or any(
        part in ('', '.', '..') or '**' in part or
        not re.fullmatch(r'[A-Za-z0-9_.*-]+', part)
        for part in pattern.split('/')
    ):
        raise ValueError(f"invalid or unsupported source pattern: {pattern!r}")


def validate_manifest(manifest):
    """Validate inventory configuration, not record schemas or projection rows."""
    if not isinstance(manifest, dict) or manifest.get('schema_version') != 2:
        raise ValueError('Invalid manifest: schema_version must be 2')
    classes = manifest.get('sync_classes')
    if not isinstance(classes, list) or not classes:
        raise ValueError('Invalid manifest: sync_classes must be a nonempty list')
    seen = set()
    for cls in classes:
        if not isinstance(cls, dict) or any(
            not isinstance(cls.get(field), str) or not cls[field].strip()
            for field in ('class_id', 'target_table', 'key')
        ):
            raise ValueError('Invalid manifest: class_id, target_table and key required')
        name = cls['class_id']
        if name in seen:
            raise ValueError(f'duplicate class: {name}')
        seen.add(name)
        sources = cls.get('sources')
        if 'source' in cls or not isinstance(sources, list) or not sources:
            raise ValueError(f'{name}: sources must be a nonempty structured list')
        for source in sources:
            if not isinstance(source, dict) or set(source) != {'path', 'required'} or type(source['required']) is not bool:
                raise ValueError(f'{name}: source requires path and boolean required')
            validate_pattern(source['path'])


def matching_source_files(repo_root: Path, pattern: str) -> set[Path]:
    """Return distinct regular files; do not traverse or accept symlinks."""
    validate_pattern(pattern)
    root = repo_root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError('repository root must be a directory')
    # Expand one path segment at a time so wildcard directories cannot traverse
    # a symlink before the check. pathlib supplies the actual glob semantics.
    paths = [root]
    for segment in pattern.split('/'):
        matches = []
        for parent in paths:
            if not parent.is_dir():
                continue
            for path in sorted(parent.glob(segment)):
                if path.is_symlink():
                    raise ValueError(f'symlink source path rejected: {path.relative_to(root)}')
                matches.append(path)
        paths = matches
    return {path.relative_to(root) for path in paths if path.is_file()}


def count_source_files(repo_root: Path, source_pattern: str) -> int:
    """Count files, not business records or prospective database rows."""
    return len(matching_source_files(repo_root, source_pattern))


def dry_run(manifest: dict, repo_root: Path) -> int:
    """Validate and report the source inventory; never perform writes."""
    validate_manifest(manifest)
    reports = []
    all_files = set()
    for cls in manifest['sync_classes']:
        files = set()
        details = []
        for source in cls['sources']:
            pattern = source['path']
            matches = matching_source_files(repo_root, pattern)
            if not matches and source['required']:
                raise ValueError(f"{cls['class_id']}: required source missing: {pattern}")
            files.update(matches)
            details.append(f"    {pattern}: {len(matches)} file(s)" +
                           (' (optional source empty)' if not matches else ''))
        if files & all_files:
            raise ValueError(f"{cls['class_id']}: source files assigned to multiple classes")
        all_files.update(files)
        reports.append((cls['class_id'], len(files), details))
    print('DRY-RUN: Git → Neon source inventory (no writes performed)')
    print(f"Manifest status: {manifest.get('status', 'unknown')}")
    for name, count, details in reports:
        print(f'  - {name}: {count} distinct source file(s)')
        for detail in details:
            print(detail)
    print(f'DRY-RUN complete. {len(all_files)} distinct source file(s). No changes made.')
    print('File counts are not record counts; projection mappings remain subject to review.')
    print('Production writes are disabled pending an explicit owner-approved DEC-*.')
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
