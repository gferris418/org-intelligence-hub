import importlib.util
import unittest

OBJ = 'OIH-0000000001-ORG-GLB-FIXTURE'
TERM = 'OIH-0000000002-TAX-GLB-MARITIME'
OTHER = 'OIH-0000000003-TAX-GLB-TRANSPORT'
LEDGER = {'entries': [
    {'uid': OBJ, 'locator': 'record:catalog/contextual-parties.json#organizations/ORG-FIXTURE', 'status': 'active'},
    {'uid': TERM, 'locator': 'record:registry/taxonomy.yaml#sectors/maritime', 'status': 'active'},
    {'uid': OTHER, 'locator': 'record:registry/taxonomy.yaml#sectors/transport', 'status': 'active'},
]}
TAXONOMY = {'sectors': [{'slug': 'maritime', 'version': 1, 'status': 'active'},
                        {'slug': 'transport', 'version': 2, 'status': 'provisional'}],
            'domains': [], 'industries': []}


def evidence():
    return {'source_ref': 'synthetic fixture', 'captured_at': '2026-12-25T00:00:00Z',
            'provenance_tier': 'reported'}


def classification(uid=TERM, version=1):
    return {'concept_uid': uid, 'concept_version': version, 'evidence': [evidence()]}


def record():
    return {'profile_version': 1, 'object_uid': OBJ,
            'labels': [{'value': 'Synthetic organization', 'language': 'en', 'evidence': [evidence()]}],
            'facets': {'sector': {'state': 'known', 'values': [classification()]},
                       'domain': {'state': 'unknown', 'values': [], 'reason': 'Not established'},
                       'industry': {'state': 'not_applicable', 'values': [], 'reason': 'No activity assigned'}},
            'steward': 'owner', 'confidentiality_tier': 'Internal'}


class MetadataTests(unittest.TestCase):
    def validate(self, data):
        self.assertIsNotNone(importlib.util.find_spec('scripts.validate_metadata'), 'metadata validator missing')
        from scripts.validate_metadata import validate_metadata
        return validate_metadata(data, LEDGER, TAXONOMY)

    def test_known_and_explicit_unknown_facets(self):
        self.assertEqual([], self.validate(record()))

    def test_multiple_sector_concepts(self):
        data = record()
        data['facets']['sector']['values'].append(classification(OTHER, 2))
        self.assertEqual([], self.validate(data))

    def test_unknown_identity(self):
        data = record()
        data['object_uid'] = 'OIH-0000000099-ORG-GLB-UNKNOWN'
        self.assertTrue(self.validate(data))

    def test_wrong_facet_and_version(self):
        data = record()
        data['facets']['sector']['values'][0]['concept_version'] = 99
        self.assertTrue(self.validate(data))
        data = record()
        data['facets']['domain'] = data['facets']['sector']
        self.assertTrue(self.validate(data))

    def test_missing_evidence_and_unknown_with_values(self):
        data = record()
        data['facets']['sector']['values'][0]['evidence'] = []
        self.assertTrue(self.validate(data))
        data = record()
        data['facets']['sector']['state'] = 'unknown'
        data['facets']['sector']['reason'] = 'Unknown'
        self.assertTrue(self.validate(data))

    def test_conflict_requires_distinct_concepts(self):
        data = record()
        data['facets']['sector']['state'] = 'conflicting'
        data['facets']['sector']['values'].append(classification())
        self.assertTrue(self.validate(data))
        data['facets']['sector']['values'][1] = classification(OTHER, 2)
        self.assertEqual([], self.validate(data))

    def test_invalid_capture_time(self):
        data = record()
        data['labels'][0]['evidence'][0]['captured_at'] = '2026-12-25'
        self.assertTrue(self.validate(data))

    def test_capture_time_without_optional_format_checkers(self):
        from unittest.mock import patch
        import jsonschema

        with patch.dict(jsonschema.FormatChecker.checkers, {}, clear=True):
            for value in ('2026-12-25', '2026-12-25T00:00:00',
                          '2026-02-30T00:00:00Z', '2026-12-25T00:00:00+00:60'):
                data = record()
                data['labels'][0]['evidence'][0]['captured_at'] = value
                self.assertTrue(self.validate(data), value)
            self.assertEqual([], self.validate(record()))
