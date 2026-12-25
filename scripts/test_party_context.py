import unittest

from scripts.party_context import active_roles, legacy_index, validate_context


def assignment(key, subject, role, scope, start='2026-01-01', end=None):
    return dict(id=key, subject_id=subject, role=role, scope_id=scope,
                valid_from=start, valid_to=end, recorded_at='2026-01-01T00:00:00Z',
                evidence_ref='synthetic-fixture', assertion_status='confirmed')


def fixture():
    return {'nodes': [
        {'id': 'a', 'kind': 'organization'}, {'id': 'b', 'kind': 'organization'},
        {'id': 'finance', 'kind': 'function'},
        {'id': 'a-fin', 'kind': 'unit', 'parent_id': 'a', 'function_id': 'finance'},
        {'id': 'b-fin', 'kind': 'unit', 'parent_id': 'b', 'function_id': 'finance'},
        {'id': 'p', 'kind': 'person'}, {'id': 'model', 'kind': 'agent_definition'},
        {'id': 'agent', 'kind': 'software_agent', 'definition_id': 'model', 'accountable_party_id': 'a'},
        {'id': 'deal1', 'kind': 'context'}, {'id': 'deal2', 'kind': 'context'},
    ], 'assignments': [
        assignment('r1', 'a', 'buyer', 'deal1', end='2026-07-01'),
        assignment('r2', 'a', 'supplier', 'deal2', start='2026-06-01'),
        assignment('r3', 'p', 'employee', 'a-fin', end='2026-07-01'),
        assignment('r4', 'p', 'employee', 'b-fin', start='2026-07-01'),
        assignment('r5', 'agent', 'researcher', 'deal1'),
        assignment('r6', 'agent', 'reviewer', 'deal2'),
    ]}


class ContextTests(unittest.TestCase):
    def test_role_change_and_concurrent_roles(self):
        data = fixture()
        self.assertEqual([], validate_context(data))
        self.assertEqual({'buyer', 'supplier'}, {r['role'] for r in active_roles(data, 'a', '2026-06-15', '2026-12-25T00:00:00Z')})
        self.assertEqual({'supplier'}, {r['role'] for r in active_roles(data, 'a', '2026-07-01', '2026-12-25T00:00:00Z')})

    def test_distinct_units_same_function(self):
        data = fixture()
        units = [n for n in data['nodes'] if n['kind'] == 'unit']
        self.assertEqual({'a', 'b'}, {n['parent_id'] for n in units})
        self.assertEqual({'finance'}, {n['function_id'] for n in units})
        self.assertEqual(['b-fin'], [r['scope_id'] for r in active_roles(data, 'p', '2026-07-01', '2026-12-25T00:00:00Z')])

    def test_agent_definition_cannot_act(self):
        data = fixture()
        data['assignments'][4]['subject_id'] = 'model'
        self.assertTrue(validate_context(data))

    def test_agent_needs_accountable_party(self):
        data = fixture()
        data['nodes'][7]['accountable_party_id'] = 'missing'
        self.assertTrue(validate_context(data))

    def test_agent_cannot_be_commercial_party(self):
        data = fixture()
        data['assignments'][4]['role'] = 'supplier'
        self.assertTrue(validate_context(data))

    def test_invalid_parent_and_cycle(self):
        data = fixture()
        data['nodes'][3]['parent_id'] = 'b-fin'
        data['nodes'][4]['parent_id'] = 'a-fin'
        self.assertTrue(validate_context(data))

    def test_missing_scope_and_duplicate_id(self):
        data = fixture()
        data['assignments'][0]['scope_id'] = 'missing'
        data['assignments'][1]['id'] = 'r1'
        self.assertGreaterEqual(len(validate_context(data)), 2)

    def test_recorded_time_and_unconfirmed_excluded(self):
        data = fixture()
        data['assignments'][0]['recorded_at'] = '2026-06-20T00:00:00Z'
        data['assignments'][1]['assertion_status'] = 'candidate'
        self.assertEqual([], active_roles(data, 'a', '2026-06-15', '2026-06-15T00:00:00Z'))

    def test_invalid_interval(self):
        data = fixture()
        data['assignments'][0]['valid_to'] = '2025-01-01'
        self.assertTrue(validate_context(data))

    def test_legacy_roles_are_not_identity_kinds(self):
        ledger = {'entries': [dict(uid='one', locator='record:registry/buyers.yaml#buyers/ENT-BUY-X', status='active'), dict(uid='two', locator='record:registry/suppliers.yaml#suppliers/ENT-SUP-Y', status='active')]}
        self.assertEqual({'one': 'organization_record', 'two': 'organization_record'}, legacy_index(ledger))


if __name__ == '__main__':
    unittest.main()
