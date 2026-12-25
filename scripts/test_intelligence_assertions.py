import importlib.util
import unittest

KINDS = {'org': 'organization', 'person': 'person', 'post': 'position',
         'unit': 'unit', 'maritime': 'domain', 'garments': 'industry', 'function': 'function'}


def fact(predicate='sector_participation', subject='org', target='maritime', **details):
    return dict(subject_uid=subject, predicate=predicate, object_uid=target,
                qualifiers=details, jurisdiction_ref='fixture jurisdiction',
                valid_from='2021-01-01', valid_to=None, end_state='unknown',
                recorded_at='2026-12-25T00:00:00Z', status='confirmed',
                evidence=[dict(source_ref='fixture official record', captured_at='2026-12-24T00:00:00Z', provenance_tier='verified')])


class IntelligenceTests(unittest.TestCase):
    def validate(self, row):
        self.assertIsNotNone(importlib.util.find_spec('scripts.intelligence_assertions'), 'typed assertion validator missing')
        from scripts.intelligence_assertions import validate_assertion
        return validate_assertion(row, KINDS)

    def test_sector_participation_is_not_a_mandate(self):
        self.assertEqual([], self.validate(fact(participation='operator')))
        self.assertTrue(self.validate(fact('government_mandate', target='maritime', participation='operator')))

    def test_mandate_needs_basis_and_function(self):
        row = fact('government_mandate', target='garments', mandate_kind='regulation', legal_basis_ref='fixture law', function_uid='function')
        self.assertEqual([], self.validate(row))
        del row['qualifiers']['legal_basis_ref']
        self.assertTrue(self.validate(row))

    def test_appointment_requires_person_and_post(self):
        self.assertEqual([], self.validate(fact('appointment', 'person', 'post', appointment_kind='substantive')))
        self.assertTrue(self.validate(fact('appointment', 'org', 'post', appointment_kind='acting')))
        self.assertTrue(self.validate(fact('appointment', 'person', 'org', appointment_kind='acting')))

    def test_unknown_end_not_ongoing(self):
        row = fact(participation='supplier')
        row['end_state'] = 'ongoing'
        self.assertTrue(self.validate(row))
        row['ongoing_checked_on'] = '2026-12-24'
        self.assertEqual([], self.validate(row))

    def test_invalid_interval_and_missing_source(self):
        row = fact(participation='operator')
        row.update(valid_to='2020-01-01', end_state='ended')
        self.assertTrue(self.validate(row))
        row = fact(participation='operator')
        row['evidence'] = []
        self.assertTrue(self.validate(row))

    def test_unresolved_and_unverified_confirmed(self):
        self.assertTrue(self.validate(fact(target='missing', participation='operator')))
        row = fact(participation='operator')
        row['evidence'][0]['provenance_tier'] = 'reported'
        self.assertTrue(self.validate(row))

    def test_occupation_is_not_an_appointment(self):
        self.assertEqual([], self.validate(fact('professional_function', 'person', 'function')))
        self.assertTrue(self.validate(fact('professional_function', 'person', 'post')))

    def test_unknown_start_can_be_recorded(self):
        row = fact(participation='operator')
        row['valid_from'] = None
        self.assertEqual([], self.validate(row))

    def test_capture_cannot_follow_recording(self):
        row = fact(participation='operator')
        row['evidence'][0]['captured_at'] = '2026-12-26T00:00:00Z'
        self.assertTrue(self.validate(row))

    def test_bad_qualifier_and_timestamp_are_rejected_without_optional_checkers(self):
        from unittest.mock import patch
        import jsonschema
        with patch.dict(jsonschema.FormatChecker.checkers, {}, clear=True):
            row = fact(participation='operator')
            row['recorded_at'] = '2026-12-25'
            self.assertTrue(self.validate(row))
            row = fact('government_mandate', target='garments', mandate_kind='regulation', legal_basis_ref='fixture law', function_uid=[])
            self.assertTrue(self.validate(row))
