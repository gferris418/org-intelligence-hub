import copy
import json
import unittest
from pathlib import Path

from scripts.validate_standards import validate_catalogue

SCHEMA = json.loads((Path(__file__).resolve().parents[1] / 'schemas/enterprise-standards.schema.json').read_text())
STANDARD = dict(id='NIST_CSF_2', authority='NIST', reference='CSF', edition='2.0', kind='framework', source_url='https://www.nist.gov/cyberframework', rights='reference-only', reviewed_at='2026-12-25', steward='owner', status='proposed', why='Map risk outcomes.')
PROFILE = dict(id='enterprise-security', standard_ids=['NIST_CSF_2'], classification_refs=['ISIC_REV4'], sectors=[], industries=[], domains=['security'], departments=['it-security'], categories=['security'], scope_note='Review scope before adoption.', status='proposed')
CLASSIFICATIONS = {'standards': [{'id': 'ISIC_REV4'}]}
TAXONOMY = {'sectors': [], 'industries': [], 'domains': [{'slug': 'security'}]}

class StandardsTests(unittest.TestCase):
    def setUp(self):
        self.data = dict(schema_version=1, standards=[copy.deepcopy(STANDARD)], profiles=[copy.deepcopy(PROFILE)])
    def check(self):
        return validate_catalogue(self.data, CLASSIFICATIONS, TAXONOMY, SCHEMA)
    def test_valid_candidate(self):
        self.assertEqual([], self.check())
    def test_duplicate_id(self):
        self.data['standards'].append(dict(STANDARD))
        self.assertTrue(any('duplicate' in e for e in self.check()))
    def test_duplicate_native_classification_id(self):
        self.data['standards'][0]['id'] = 'ISIC_REV4'
        self.assertTrue(any('classification' in e for e in self.check()))
    def test_unknown_reference(self):
        self.data['profiles'][0]['standard_ids'] = ['MISSING']
        self.assertTrue(any('unknown standard' in e for e in self.check()))
    def test_unknown_classification(self):
        self.data['profiles'][0]['classification_refs'] = ['MISSING']
        self.assertTrue(any('unknown classification' in e for e in self.check()))
    def test_unknown_taxonomy(self):
        self.data['profiles'][0]['domains'] = ['invented']
        self.assertTrue(any('unknown domains' in e for e in self.check()))
    def test_invalid_date_and_adoption_claim(self):
        self.data['standards'][0].update(reviewed_at='2026-02-30', status='certified')
        self.assertGreaterEqual(len(self.check()), 2)
    def test_duplicate_edition_under_different_id(self):
        self.data['standards'].append(dict(STANDARD, id='OTHER'))
        self.assertTrue(any('duplicate edition' in e for e in self.check()))
    def test_duplicate_profile(self):
        self.data['profiles'].append(copy.deepcopy(PROFILE))
        self.assertTrue(any('duplicate profile' in e for e in self.check()))
