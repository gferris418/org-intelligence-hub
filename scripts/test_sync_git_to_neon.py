"""Synthetic filesystem regression tests; no production connections."""
import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import sync_git_to_neon as sync


class SyncInventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('synthetic fixture\n', encoding='utf-8')
        return p

    def source(self, path, required=True):
        return {'path': path, 'required': required}

    def cls(self, *sources, name='test'):
        return {'class_id': name, 'target_table': 'fixture', 'key': 'id', 'sources': list(sources)}

    def report(self, *classes):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = sync.dry_run({'schema_version': 2, 'sync_classes': list(classes)}, self.root)
        return result, out.getvalue()

    def test_prefixed_file_glob(self):
        self.write('registers/opportunities/OPP-2026-001.md')
        self.write('registers/opportunities/README.md')
        self.assertEqual(1, sync.count_source_files(self.root, 'registers/opportunities/OPP-*.md'))

    def test_nested_project_plan_glob(self):
        self.write('registers/projects/PRJ-2026-001/plan.md')
        self.write('registers/projects/PRJ-2026-001/notes.md')
        self.assertEqual(1, sync.count_source_files(self.root, 'registers/projects/PRJ-*/plan.md'))

    def test_exact_and_glob_overlap_counted_once(self):
        self.write('registry/buyers.yaml')
        result, text = self.report(self.cls(self.source('registry/buyers.yaml'), self.source('registry/b*.yaml')))
        self.assertEqual(0, result)
        self.assertIn('1 distinct source file(s)', text)

    def test_required_missing_fails(self):
        with self.assertRaisesRegex(ValueError, 'required source missing'):
            self.report(self.cls(self.source('registry/missing.yaml')))

    def test_optional_empty_is_reported(self):
        result, text = self.report(self.cls(self.source('registers/decisions/DEC-*.md', False)))
        self.assertEqual(0, result)
        self.assertIn('optional source empty', text)
        self.assertIn('0 distinct source file(s)', text)

    def test_each_required_source_must_exist(self):
        self.write('registry/buyers.yaml')
        with self.assertRaisesRegex(ValueError, 'required source missing'):
            self.report(self.cls(self.source('registry/buyers.yaml'), self.source('registry/suppliers.yaml')))

    def test_unsafe_or_unsupported_patterns_rejected(self):
        for pattern in ('../outside.yaml', '/tmp/secret.yaml', 'C:/data.yaml', 'registry/*.yaml (notes)', 'registry/**/data.yaml', 'registry/[ab].yaml', 'registry//x.yaml', 'registry/./x.yaml', ''):
            with self.subTest(pattern=pattern), self.assertRaises(ValueError):
                sync.count_source_files(self.root, pattern)

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as outside:
            (Path(outside) / 'file.yaml').write_text('synthetic')
            (self.root / 'escape').symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                sync.count_source_files(self.root, 'escape/*.yaml')

    def test_duplicate_class_rejected(self):
        self.write('registry/buyers.yaml')
        cls = self.cls(self.source('registry/buyers.yaml'))
        with self.assertRaisesRegex(ValueError, 'duplicate class'):
            self.report(cls, cls)

    def test_overlapping_classes_rejected(self):
        self.write('registry/buyers.yaml')
        with self.assertRaisesRegex(ValueError, 'multiple classes'):
            self.report(self.cls(self.source('registry/buyers.yaml')), self.cls(self.source('registry/buyers.yaml'), name='other'))

    def test_invalid_manifest_fails(self):
        for value in ('yes', None, 1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.report(self.cls(self.source('registry/buyers.yaml', value)))
        with self.assertRaises(ValueError):
            self.report()

    def test_manifest_scope_and_no_writes(self):
        manifest = sync.load_manifest(Path(__file__).resolve().parents[1] / 'catalog/sync-manifest.yaml')
        for p in ('registry/companies.yaml','registry/buyers.yaml','registry/suppliers.yaml','registry/products.yaml','registry/projects.yaml','registry/relations.yaml','registry/taxonomy.yaml','registry/party-roles.yaml','registers/projects/PRJ-2026-001/plan.md','registers/decisions/DEC-2026-001.md','registers/opportunities/OPP-2026-001.md'):
            self.write(p)
        before = {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(0, sync.execute_sync(manifest, self.root, True))
        self.assertIn('9 distinct source file(s)', out.getvalue())
        self.assertEqual(before, {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_non_dry_run_stays_denied_with_dummy_credential(self):
        result = subprocess.run([sys.executable, str(Path(sync.__file__)), '--no-dry-run'], capture_output=True, text=True, env={**os.environ, 'DB_PRIMARY_URL': 'synthetic-not-a-credential'}, check=False)
        self.assertNotEqual(0, result.returncode)
        self.assertIn('production writes are disabled', result.stderr)


if __name__ == '__main__':
    unittest.main()
