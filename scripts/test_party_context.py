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


# Persistent catalogue fixtures: entirely synthetic; ledger aliases are real join contracts.
from copy import deepcopy
from scripts import party_context as pc


def registry_fixture():
    data = {k: [] for k in ('organizations', 'people', 'units', 'positions',
                            'agent_instances', 'contexts', 'functions',
                            'role_definitions', 'assignments', 'revisions')}
    data['schema_version'] = 1
    data['functions'] = [{'id': 'FUNC-FINANCE', 'label': 'Finance'}]
    data['units'] = [
        {'id': 'UNIT-A-FIN', 'name': 'Finance', 'parent_id': 'ENT-BUY-BD-A', 'function_id': 'FUNC-FINANCE', 'evidence_ref': 'fixture'},
        {'id': 'UNIT-B-FIN', 'name': 'Finance', 'parent_id': 'OWN-BD-B', 'function_id': 'FUNC-FINANCE', 'evidence_ref': 'fixture'},
    ]
    data['contexts'] = [{'id': 'CTX-CONTRACT', 'name': 'Contract', 'context_kind': 'contract', 'evidence_ref': 'fixture'}]
    data['role_definitions'] = [
        {'id': 'RLD-BUYER', 'label': 'Buyer', 'subject_kinds': ['organization'], 'scope_kinds': ['context']},
        {'id': 'RLD-SUPPLIER', 'label': 'Supplier', 'subject_kinds': ['organization'], 'scope_kinds': ['context']},
    ]
    data['assignments'] = [
        {'id': 'ASG-ONE', 'subject_id': 'ENT-BUY-BD-A', 'role_id': 'RLD-BUYER', 'scope_id': 'CTX-CONTRACT', 'counterparty_id': 'OWN-BD-B', 'own_company_id': 'OWN-BD-B'},
        {'id': 'ASG-TWO', 'subject_id': 'ENT-BUY-BD-A', 'role_id': 'RLD-SUPPLIER', 'scope_id': 'CTX-CONTRACT', 'counterparty_id': 'OWN-BD-B', 'own_company_id': 'OWN-BD-B'},
    ]
    def rev(key, assignment, seq, at, status='confirmed', end=None):
        return {'id': key, 'assignment_id': assignment, 'revision_no': seq,
                'valid_from': '2026-01-01', 'valid_to': end,
                'recorded_at': at, 'status': status, 'evidence_ref': 'fixture'}
    data['revisions'] = [
        rev('REV-ONE', 'ASG-ONE', 1, '2026-01-01T00:00:00Z'),
        rev('REV-TWO', 'ASG-TWO', 1, '2026-01-01T00:00:00Z'),
        rev('REV-THREE', 'ASG-ONE', 2, '2026-07-01T00:00:00Z', end='2026-03-01'),
        rev('REV-FOUR', 'ASG-TWO', 2, '2026-08-01T00:00:00Z', status='retracted'),
    ]
    entries = []
    def add(alias, locator, kind):
        uid = f'OIH-{len(entries)+1:010d}-{kind}-GLB-FIXTURE'
        entries.append({'uid': uid, 'locator': locator, 'aliases': [alias], 'status': 'active'})
    add('ENT-BUY-BD-A', 'record:registry/buyers.yaml#buyers/ENT-BUY-BD-A', 'BUY')
    add('OWN-BD-B', 'record:registry/companies.yaml#companies/OWN-BD-B', 'OWN')
    kinds = {'units': 'UNIT', 'contexts': 'CTX', 'functions': 'FUNC',
             'role_definitions': 'RLD', 'assignments': 'ROLE', 'revisions': 'REV'}
    for collection, kind in kinds.items():
        for row in data[collection]:
            add(row['id'], f"record:catalog/contextual-parties.json#{collection}/{row['id']}", kind)
    return data, {'entries': entries}


class RegistryTests(unittest.TestCase):
    def test_durable_query_contract(self):
        self.assertTrue(callable(getattr(pc, 'registry_roles_as_of', None)),
                        'missing revision-aware durable query')

    def test_correction_and_retraction_as_of(self):
        data, ledger = registry_fixture()
        self.assertEqual([], pc.validate_registry(data, ledger))
        def roles(known):
            return {r['role_id'] for r in pc.registry_roles_as_of(data, ledger, 'ENT-BUY-BD-A', '2026-06-01', known)}
        self.assertEqual({'RLD-BUYER', 'RLD-SUPPLIER'}, roles('2026-06-15T00:00:00Z'))
        self.assertEqual({'RLD-SUPPLIER'}, roles('2026-07-15T00:00:00Z'))
        self.assertEqual(set(), roles('2026-08-15T00:00:00Z'))

    def test_uid_and_alias_query_same_identity(self):
        data, ledger = registry_fixture()
        uid = ledger['entries'][0]['uid']
        args = ('2026-02-01', '2026-06-01T00:00:00Z')
        self.assertEqual(pc.registry_roles_as_of(data, ledger, uid, *args),
                         pc.registry_roles_as_of(data, ledger, 'ENT-BUY-BD-A', *args))
        self.assertEqual([], pc.registry_roles_as_of(data, ledger, uid, *args, own_company_id='ENT-BUY-BD-A'))

    def test_unregistered_identity_rejected(self):
        data, ledger = registry_fixture()
        data['assignments'][0]['subject_id'] = 'ORG-UNREGISTERED'
        self.assertTrue(pc.validate_registry(data, ledger))

    def test_missing_revision_and_duplicate_sequence_rejected(self):
        data, ledger = registry_fixture()
        data['revisions'][2]['revision_no'] = 1
        self.assertTrue(pc.validate_registry(data, ledger))
        data, ledger = registry_fixture()
        data['revisions'] = [r for r in data['revisions'] if r['assignment_id'] != 'ASG-ONE']
        self.assertTrue(pc.validate_registry(data, ledger))

    def test_history_is_append_only(self):
        data, ledger = registry_fixture()
        previous = deepcopy(data)
        data['revisions'][0]['evidence_ref'] = 'rewritten'
        self.assertTrue(pc.validate_registry_history(data, previous))
        data = deepcopy(previous)
        data['assignments'][0]['scope_id'] = 'UNIT-A-FIN'
        self.assertTrue(pc.validate_registry_history(data, previous))
        self.assertEqual([], pc.validate_registry_history(previous, previous))

    def test_same_name_units_remain_distinct_and_cycles_fail(self):
        data, ledger = registry_fixture()
        self.assertEqual([], pc.validate_registry(data, ledger))
        data['units'][0]['parent_id'] = 'UNIT-B-FIN'
        data['units'][1]['parent_id'] = 'UNIT-A-FIN'
        self.assertTrue(pc.validate_registry(data, ledger))

    def test_invalid_role_scope_and_candidate(self):
        data, ledger = registry_fixture()
        data['assignments'][0]['scope_id'] = 'FUNC-FINANCE'
        self.assertTrue(pc.validate_registry(data, ledger))
        data, ledger = registry_fixture()
        data['revisions'][0]['status'] = 'candidate'
        roles = pc.registry_roles_as_of(data, ledger, 'ENT-BUY-BD-A', '2026-02-01', '2026-06-01T00:00:00Z')
        self.assertEqual(['RLD-SUPPLIER'], [r['role_id'] for r in roles])


class MigrationPlanTests(unittest.TestCase):
    def test_migration_plan_contract(self):
        self.assertTrue(callable(getattr(pc, 'migration_plan', None)),
                        'missing read-only migration planner')

    def sources(self):
        return {
            'registry/companies.yaml': {'companies': [
                {'id': 'OWN-BD-B', 'name': 'Same Name', 'status': 'unknown'}]},
            'registry/buyers.yaml': {'buyers': [
                {'id': 'ENT-BUY-BD-A', 'name': 'Same Name', 'status': 'candidate',
                 'unit_type': 'department', 'parent_org_id': 'OWN-BD-B'}]},
            'registry/suppliers.yaml': {'suppliers': []},
            'registry/people.yaml': {'people': []},
            'catalog/capabilities.yaml': {'components': []},
            'registry/party-roles.yaml': {'party_roles': []},
        }

    def test_exact_mapping_without_role_inference(self):
        data, ledger = registry_fixture()
        data['assignments'] = []
        data['revisions'] = []
        ledger['entries'] = [r for r in ledger['entries'] if not any(
            x in r['locator'] for x in ('#assignments/', '#revisions/'))]
        result = pc.migration_plan(data, ledger, self.sources())
        self.assertEqual(2, result['counts']['legacy_organizations'])
        self.assertEqual(0, result['counts']['role_assignments'])
        self.assertEqual(1, result['counts']['company_scopes'])
        self.assertEqual(2, result['counts']['units'])
        self.assertEqual(1, len(result['reviews']['possible_name_collisions']))
        self.assertEqual(1, len(result['reviews']['legacy_structure']))
        self.assertEqual('review_required', result['status'])
        self.assertEqual(result, pc.migration_plan(data, ledger, self.sources()))
        self.assertFalse(result['writes_performed'])

    def test_unmapped_legacy_record_fails(self):
        data, ledger = registry_fixture()
        sources = self.sources()
        sources['registry/buyers.yaml']['buyers'][0]['id'] = 'ENT-BUY-BD-MISSING'
        with self.assertRaises(ValueError):
            pc.migration_plan(data, ledger, sources)

    def test_roles_and_revisions_are_only_explicit_assertions(self):
        data, ledger = registry_fixture()
        result = pc.migration_plan(data, ledger, self.sources())
        self.assertEqual(2, result['counts']['role_assignments'])
        self.assertEqual(4, result['counts']['role_revisions'])
        self.assertEqual(1, result['counts']['company_scopes'])
        self.assertEqual(['nodes', 'aliases', 'company_scopes', 'role_definitions',
                          'role_assignments', 'role_revisions'], result['insert_order'])
        self.assertNotIn('name', result['records']['nodes'][0])
        by_uid = {n['uid']: i for i, n in enumerate(result['records']['nodes'])}
        for row in result['records']['nodes']:
            if row.get('parent_uid'):
                self.assertLess(by_uid[row['parent_uid']], by_uid[row['uid']])



class OfficeholderTests(unittest.TestCase):
    def test_2021_home_minister_and_distinct_terms(self):
        from json import loads
        data = loads((pc.ROOT / pc.REGISTRY_PATH).read_text())
        ledger = loads((pc.ROOT / "registry/identifiers.json").read_text())
        sources = loads((pc.ROOT / "catalog/intelligence-assertions.json").read_text())
        args = (data, ledger, sources, "POST-BD-MHA-MINISTER")
        rows = pc.officeholders_as_of(*args, "2021-06-01", "2026-12-25T13:00:00Z")
        self.assertEqual(1, len(rows))
        self.assertEqual("Asaduzzaman Khan", rows[0]["person_name"])
        self.assertTrue(rows[0]["source"]["url"].startswith("https://moha.gov.bd/"))
        older = pc.officeholders_as_of(*args, "2016-06-01", "2026-12-25T13:00:00Z")
        self.assertEqual(rows[0]["person_uid"], older[0]["person_uid"])
        self.assertNotEqual(rows[0]["assignment_uid"], older[0]["assignment_uid"])
        self.assertEqual([], pc.officeholders_as_of(*args, "2021-06-01", "2020-01-01T00:00:00Z"))
        self.assertEqual([], pc.officeholders_as_of(*args, "2025-06-01", "2026-12-25T13:00:00Z"))

    def test_missing_source_and_unknown_post_rejected(self):
        from json import loads
        data = loads((pc.ROOT / pc.REGISTRY_PATH).read_text())
        ledger = loads((pc.ROOT / "registry/identifiers.json").read_text())
        sources = loads((pc.ROOT / "catalog/intelligence-assertions.json").read_text())
        with self.assertRaises(ValueError):
            pc.officeholders_as_of(data, ledger, sources, "POST-NOT-REGISTERED",
                                   "2021-06-01", "2026-12-25T13:00:00Z")
        sources["sources"] = []
        with self.assertRaises(ValueError):
            pc.officeholders_as_of(data, ledger, sources, "POST-BD-MHA-MINISTER",
                                   "2021-06-01", "2026-12-25T13:00:00Z")

    def test_correction_and_uncertain_open_end(self):
        from json import loads
        data = loads((pc.ROOT / pc.REGISTRY_PATH).read_text())
        ledger = loads((pc.ROOT / "registry/identifiers.json").read_text())
        sources = loads((pc.ROOT / "catalog/intelligence-assertions.json").read_text())
        revision = next(r for r in data["revisions"] if r["valid_from"] == "2019-01-07")
        revision["valid_to"] = None
        rows = pc.officeholders_as_of(data, ledger, sources, "POST-BD-MHA-MINISTER",
                                      "2021-06-01", "2026-12-25T13:00:00Z")
        self.assertEqual("uncertain", rows[0]["temporal_status"])
        revision["status"] = "retracted"
        self.assertEqual([], pc.officeholders_as_of(data, ledger, sources,
                         "POST-BD-MHA-MINISTER", "2021-06-01", "2026-12-25T13:00:00Z"))


if __name__ == '__main__':
    unittest.main()
