"""Read-only identity/context pilot. Not an authorization or persistence API."""
from datetime import date, datetime

import jsonschema

KEY = {'type': 'string', 'minLength': 1}
KINDS = ['organization', 'unit', 'person', 'function', 'position',
         'agent_definition', 'software_agent', 'context']
COMMERCIAL = {'buyer', 'supplier', 'customer', 'partner', 'competitor'}
MEMBERSHIP = {'employee', 'director', 'member', 'shareholder'}
ACTIVITY = {'researcher', 'reviewer', 'planner', 'executor'}


def obj(required, properties):
    return {'type': 'object', 'required': required, 'properties': properties,
            'additionalProperties': False}


SCHEMA = {'$schema': 'https://json-schema.org/draft/2020-12/schema', **obj(
    ['nodes', 'assignments'], {
        'nodes': {'type': 'array', 'items': obj(['id', 'kind'], {
            'id': KEY, 'kind': {'enum': KINDS}, 'parent_id': KEY,
            'function_id': KEY, 'definition_id': KEY, 'accountable_party_id': KEY,
        })},
        'assignments': {'type': 'array', 'items': obj(
            ['id', 'subject_id', 'role', 'scope_id', 'valid_from', 'valid_to',
             'recorded_at', 'evidence_ref', 'assertion_status'], {
                'id': KEY, 'subject_id': KEY, 'role': {'enum': sorted(COMMERCIAL | MEMBERSHIP | ACTIVITY)},
                'scope_id': KEY, 'valid_from': {'type': 'string', 'format': 'date'},
                'valid_to': {'type': ['string', 'null'], 'format': 'date'},
                'recorded_at': {'type': 'string', 'format': 'date-time'},
                'evidence_ref': KEY, 'assertion_status': {'enum': ['candidate', 'confirmed']},
            })},
    })}


def timestamp(value):
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('timestamp needs offset')
    return result


def validate_context(data):
    validator = jsonschema.Draft202012Validator(SCHEMA, format_checker=jsonschema.FormatChecker())
    errors = [f'{e.json_path}: {e.message}' for e in validator.iter_errors(data)]
    if errors:
        return sorted(errors)
    nodes, ids = {}, set()
    for n in data['nodes']:
        if n['id'] in ids:
            errors.append(f"duplicate identity {n['id']}")
        ids.add(n['id'])
        nodes[n['id']] = n
    def kind(key):
        return nodes.get(key, {}).get('kind')
    for n in nodes.values():
        key, k = n['id'], n['kind']
        required = {'unit': {'parent_id'}, 'position': {'parent_id'},
                    'software_agent': {'definition_id', 'accountable_party_id'}}.get(k, set())
        allowed = required | ({'function_id'} if k == 'unit' else set())
        for field in ('parent_id', 'function_id', 'definition_id', 'accountable_party_id'):
            if field in required and field not in n or field in n and field not in allowed:
                errors.append(f'{key}: invalid {field} for {k}')
        for field, kinds in [('parent_id', {'organization', 'unit'}), ('function_id', {'function'}),
                             ('definition_id', {'agent_definition'}), ('accountable_party_id', {'person', 'organization'})]:
            if field in n and kind(n[field]) not in kinds:
                errors.append(f'{key}: unresolved or wrong-kind {field}')
        seen, cursor = {key}, n.get('parent_id')
        while cursor in nodes:
            if cursor in seen:
                errors.append(f'{key}: parent cycle')
                break
            seen.add(cursor)
            cursor = nodes[cursor].get('parent_id')
    for r in data['assignments']:
        key, role = r['id'], r['role']
        if key in ids:
            errors.append(f'duplicate identity {key}')
        ids.add(key)
        subject, scope = kind(r['subject_id']), kind(r['scope_id'])
        if role in COMMERCIAL:
            valid = subject in {'organization', 'unit', 'person'} and scope == 'context'
        elif role in MEMBERSHIP:
            valid = subject in {'organization', 'person'} and scope in {'organization', 'unit', 'position'}
        else:
            valid = subject in {'person', 'software_agent'} and scope in {'context', 'unit', 'organization'}
        if not valid:
            errors.append(f'{key}: incompatible subject or scope')
        if r['valid_to'] is not None and date.fromisoformat(r['valid_to']) <= date.fromisoformat(r['valid_from']):
            errors.append(f'{key}: invalid half-open interval')
    return sorted(errors)


def active_roles(data, subject_id, valid_on, known_at):
    errors = validate_context(data)
    if errors:
        raise ValueError('; '.join(errors))
    day, known = date.fromisoformat(valid_on), timestamp(known_at)
    return sorted((r for r in data['assignments'] if r['subject_id'] == subject_id
                   and r['assertion_status'] == 'confirmed'
                   and date.fromisoformat(r['valid_from']) <= day
                   and (r['valid_to'] is None or day < date.fromisoformat(r['valid_to']))
                   and timestamp(r['recorded_at']) <= known), key=lambda r: r['id'])


def legacy_index(ledger):
    """Classify existing record references, never infer factual roles or legal status."""
    prefixes = {'record:registry/companies.yaml#companies/': 'organization_record',
                'record:registry/buyers.yaml#buyers/': 'organization_record',
                'record:registry/suppliers.yaml#suppliers/': 'organization_record',
                'record:registry/people.yaml#people/': 'person_record',
                'record:catalog/capabilities.yaml#components/agent-': 'agent_definition'}
    result = {}
    for row in ledger['entries']:
        if row['status'] != 'active':
            continue
        for prefix, category in prefixes.items():
            if row['locator'].startswith(prefix):
                result[row['uid']] = category
                break
    return result

# PHA-87: durable, role-neutral catalogue. The earlier synthetic pilot stays compatible.
# Registry references resolve exact active UIDs or aliases; they do not grant access.
import argparse
import json
import subprocess
from pathlib import Path

REGISTRY_PATH = 'catalog/contextual-parties.json'
REGISTRY_SCHEMA = 'schemas/contextual-parties.schema.json'
ROOT = Path(__file__).resolve().parents[1]
COLLECTION_KINDS = {
    'organizations': 'organization', 'people': 'person', 'units': 'unit',
    'positions': 'position', 'agent_instances': 'software_agent',
    'contexts': 'context', 'functions': 'function',
    'role_definitions': 'role_definition', 'assignments': 'assignment',
    'revisions': 'revision',
}


def registry_index(data, ledger):
    """Index existing identities and exact catalogue record locators.

    Legacy organization records are references only: no legal status, identity
    equivalence, ownership, or buyer/supplier role is inferred from the prefix.
    """
    active, aliases, kinds, errors = {}, {}, {}, []
    for row in ledger['entries']:
        if row['status'] != 'active':
            continue
        uid = row['uid']
        if row['locator'] in active:
            errors.append(f"duplicate active locator: {row['locator']}")
        active[row['locator']] = row
        for key in [uid, *row['aliases']]:
            if key in aliases and aliases[key] != uid:
                errors.append(f'ambiguous reference: {key}')
            aliases[key] = uid
    for uid, kind in legacy_index(ledger).items():
        kinds[uid] = {'organization_record': 'organization',
                      'person_record': 'person',
                      'agent_definition': 'agent_definition'}[kind]
    own = {r['uid'] for loc, r in active.items()
           if loc.startswith('record:registry/companies.yaml#companies/')}
    seen = set()
    for collection, kind in COLLECTION_KINDS.items():
        for row in data[collection]:
            key = row['id']
            loc = f'{REGISTRY_PATH}#{collection}/{key}'
            registered = active.get('record:' + loc)
            if key in seen:
                errors.append(f'duplicate registry ID: {key}')
            seen.add(key)
            if registered is None or key not in registered['aliases']:
                errors.append(f'unregistered registry identity: {key}')
                continue
            uid = registered['uid']
            if aliases.get(key) != uid or uid in kinds:
                errors.append(f'conflicting registry identity: {key}')
            kinds[uid] = kind
    return aliases, kinds, own, errors


def validate_registry(data, ledger, schema=None):
    """Validate structure, references, role scopes and append-only revision chain."""
    if schema is None:
        schema = json.loads((ROOT / REGISTRY_SCHEMA).read_text(encoding='utf-8'))
    validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
    errors = [f'{e.json_path}: {e.message}' for e in validator.iter_errors(data)]
    if errors:
        return sorted(errors)
    aliases, kinds, own, errors = registry_index(data, ledger)

    def resolve(key):
        return aliases.get(key)

    def kind(key):
        return kinds.get(resolve(key))

    def expect(row, field, allowed):
        if kind(row.get(field)) not in allowed:
            errors.append(f"{row['id']}: unresolved or wrong-kind {field}")

    parents = {}
    for row in data['units'] + data['positions']:
        expect(row, 'parent_id', {'organization', 'unit'})
        if 'function_id' in row:
            expect(row, 'function_id', {'function'})
        parents[resolve(row['id'])] = resolve(row['parent_id'])
    for uid in parents:
        seen, cursor = {uid}, parents[uid]
        while cursor is not None and cursor in parents:
            if cursor in seen:
                errors.append(f'parent cycle: {uid}')
                break
            seen.add(cursor)
            cursor = parents[cursor]
    for row in data['agent_instances']:
        expect(row, 'definition_id', {'agent_definition'})
        expect(row, 'accountable_party_id', {'organization', 'person'})
    defs = {resolve(r['id']): r for r in data['role_definitions']}
    assignments = {resolve(r['id']): r for r in data['assignments']}
    commercial = {'RLD-BUYER', 'RLD-SUPPLIER', 'RLD-CUSTOMER', 'RLD-PARTNER',
                  'RLD-COMPETITOR', 'RLD-MANUFACTURER', 'RLD-DISTRIBUTOR',
                  'RLD-TENDERER', 'RLD-LOCAL-AGENT'}
    for row in data['role_definitions']:
        if row['id'] in commercial and (set(row['subject_kinds']) - {'organization', 'unit', 'person'}
                                        or set(row['scope_kinds']) != {'context'}):
            errors.append(f"{row['id']}: incompatible commercial role definition")
    for row in data['assignments']:
        definition = defs.get(resolve(row['role_id']))
        if not definition:
            errors.append(f"{row['id']}: unknown role definition")
        else:
            expect(row, 'subject_id', set(definition['subject_kinds']))
            expect(row, 'scope_id', set(definition['scope_kinds']))
        if row['counterparty_id'] is not None:
            expect(row, 'counterparty_id', {'organization', 'unit', 'person'})
        if row['own_company_id'] is not None and resolve(row['own_company_id']) not in own:
            errors.append(f"{row['id']}: unknown operating-company scope")
    by_assignment = {key: [] for key in assignments}
    for row in data['revisions']:
        key = resolve(row['assignment_id'])
        if key not in by_assignment:
            errors.append(f"{row['id']}: unknown assignment")
            continue
        by_assignment[key].append(row)
        if row['valid_to'] is not None and date.fromisoformat(row['valid_to']) <= date.fromisoformat(row['valid_from']):
            errors.append(f"{row['id']}: invalid half-open interval")
        try:
            timestamp(row['recorded_at'])
        except ValueError:
            errors.append(f"{row['id']}: invalid recorded timestamp")
    for key, rows in by_assignment.items():
        rows = sorted(rows, key=lambda r: r['revision_no'])
        if not rows or [r['revision_no'] for r in rows] != list(range(1, len(rows) + 1)):
            errors.append(f'{key}: missing or noncontiguous revision sequence')
        try:
            times = [timestamp(r['recorded_at']) for r in rows]
            if any(b <= a for a, b in zip(times, times[1:])):
                errors.append(f'{key}: recorded timestamps must strictly increase')
        except ValueError:
            pass
    return sorted(set(errors))


def validate_registry_history(data, previous):
    """Retain prior assignments and revisions verbatim; corrections append revisions."""
    errors = []
    for collection in ('assignments', 'revisions', 'role_definitions'):
        current = {r['id']: r for r in data[collection]}
        for before in previous.get(collection, []):
            if current.get(before['id']) != before:
                errors.append(f"{collection}: historical record changed or removed: {before['id']}")
    return sorted(errors)


def registry_roles_as_of(data, ledger, subject_id, valid_on, known_at, *, own_company_id=None):
    """Return confirmed relationships at effective date and observation time.

    Latest known revision wins BEFORE effective-date/status filtering, so a
    correction or retraction cannot accidentally resurrect an earlier record.
    This is a data query, not authorization or an assertion of legal capacity.
    """
    errors = validate_registry(data, ledger)
    if errors:
        raise ValueError('; '.join(errors))
    aliases, kinds, _, _ = registry_index(data, ledger)
    subject = aliases.get(subject_id)
    if subject not in kinds:
        raise ValueError('unknown subject')
    scope = aliases.get(own_company_id) if own_company_id is not None else None
    if own_company_id is not None and scope is None:
        raise ValueError('unknown company filter')
    day, known = date.fromisoformat(valid_on), timestamp(known_at)
    latest = {}
    for row in data['revisions']:
        if timestamp(row['recorded_at']) <= known:
            key = aliases[row['assignment_id']]
            if key not in latest or row['revision_no'] > latest[key]['revision_no']:
                latest[key] = row
    result = []
    for assignment in data['assignments']:
        if aliases[assignment['subject_id']] != subject:
            continue
        if own_company_id is not None and aliases.get(assignment['own_company_id']) != scope:
            continue
        row = latest.get(aliases[assignment['id']])
        if row is None or row['status'] != 'confirmed':
            continue
        if not (date.fromisoformat(row['valid_from']) <= day and
                (row['valid_to'] is None or day < date.fromisoformat(row['valid_to']))):
            continue
        result.append({**assignment, 'assignment_uid': aliases[assignment['id']],
                       'subject_uid': subject, 'scope_uid': aliases[assignment['scope_id']],
                       'revision': dict(row)})
    return sorted(result, key=lambda r: r['assignment_uid'])




# PHA-95: public-office terms are assignments, not duplicate person identities.
OFFICEHOLDER_ROLE = 'RLD-PUBLIC-OFFICEHOLDER'
OFFICEHOLDER_SOURCE_PATH = 'catalog/intelligence-assertions.json'


def officeholder_sources(ledger, sources):
    active = {r['locator']: r['uid'] for r in ledger['entries'] if r['status'] == 'active'}
    result = {}
    for row in sources['sources']:
        uid = active.get(f"record:{OFFICEHOLDER_SOURCE_PATH}#sources/{row['id']}")
        if not uid or uid in result or not row.get('url', '').startswith('https://'):
            raise ValueError('invalid registered officeholder source')
        result[uid] = row
    return result


def validate_officeholder_evidence(data, ledger, sources):
    aliases, kinds, _, errors = registry_index(data, ledger)
    if errors:
        return errors
    role = aliases.get(OFFICEHOLDER_ROLE)
    if role is None:
        return []
    definitions = [r for r in data['role_definitions'] if aliases[r['id']] == role]
    if len(definitions) != 1 or set(definitions[0]['subject_kinds']) != {'person'} or set(definitions[0]['scope_kinds']) != {'position'}:
        return ['public officeholder must be a person scoped to a position']
    registered = officeholder_sources(ledger, sources)
    assignments = {aliases[r['id']]: r for r in data['assignments'] if aliases[r['role_id']] == role}
    people = {aliases[r['id']]: r for r in data['people']}
    posts = {aliases[r['id']]: r for r in data['positions']}
    for row in assignments.values():
        for uid, collection in ((aliases[row['subject_id']], people), (aliases[row['scope_id']], posts)):
            # Legacy people retain their own source-of-record; new-model people
            # and posts require canonical evidence source references.
            if uid in collection and collection[uid]['evidence_ref'] not in registered:
                errors.append(f"{row['id']}: missing registered person/post evidence")
        if row['counterparty_id'] is not None or row['own_company_id'] is not None:
            errors.append(f"{row['id']}: public appointment is not a commercial relationship")
    for r in data['revisions']:
        if aliases[r['assignment_id']] in assignments and r['evidence_ref'] not in registered:
            errors.append(f"{r['id']}: missing registered appointment evidence")
    return sorted(set(errors))


def officeholders_as_of(data, ledger, sources, post_id, valid_on, known_at):
    """Return source-backed confirmed terms at two times, preserving uncertainty.

    The date-only source's reported end date is conservatively exclusive.
    No precise handover time or vacancy is inferred. Open ends are uncertain.
    Concurrent terms are retained instead of silently selecting a winner.
    """
    errors = validate_registry(data, ledger)
    if not errors:
        errors = validate_officeholder_evidence(data, ledger, sources)
    if errors:
        raise ValueError('; '.join(errors))
    aliases, kinds, _, _ = registry_index(data, ledger)
    post = aliases.get(post_id)
    if kinds.get(post) != 'position':
        raise ValueError('unknown or non-position post')
    day, known = date.fromisoformat(valid_on), timestamp(known_at)
    registered = officeholder_sources(ledger, sources)
    role = aliases.get(OFFICEHOLDER_ROLE)
    people = {aliases[r['id']]: r['name'] for r in data['people']}
    positions = {aliases[r['id']]: r for r in data['positions']}
    latest = {}
    for r in data['revisions']:
        key = aliases[r['assignment_id']]
        if timestamp(r['recorded_at']) <= known and (key not in latest or r['revision_no'] > latest[key]['revision_no']):
            latest[key] = r
    result = []
    for a in data['assignments']:
        if aliases[a['role_id']] != role or aliases[a['scope_id']] != post:
            continue
        key = aliases[a['id']]
        r = latest.get(key)
        if not r or r['status'] != 'confirmed':
            continue
        start = date.fromisoformat(r['valid_from'])
        end = date.fromisoformat(r['valid_to']) if r['valid_to'] else None
        if day < start or (end is not None and day >= end):
            continue
        subject = aliases[a['subject_id']]
        result.append(dict(person_uid=subject, person_name=people.get(subject),
                           post_uid=post, post_name=positions[post]['name'],
                           organization_or_unit_uid=aliases[positions[post]['parent_id']],
                           assignment_uid=key, revision=dict(r),
                           source=registered[r['evidence_ref']],
                           temporal_status='uncertain' if end is None or day == start else 'supported'))
    if len(result) > 1:
        for row in result:
            row['temporal_status'] = 'uncertain'
    return sorted(result, key=lambda r: r['assignment_uid'])


# PHA-90: deterministic source reconciliation. No database connection, SQL, or writes.
import hashlib
import unicodedata
import yaml

LEGACY_SOURCES = {
    'registry/companies.yaml': ('companies', 'organization'),
    'registry/buyers.yaml': ('buyers', 'organization'),
    'registry/suppliers.yaml': ('suppliers', 'organization'),
    'registry/people.yaml': ('people', 'person'),
    'catalog/capabilities.yaml': ('components', 'agent_definition'),
}
MIGRATION_ORDER = ['nodes', 'aliases', 'company_scopes', 'role_definitions',
                   'role_assignments', 'role_revisions']


def migration_plan(data, ledger, sources):
    """Candidate rows only. Git is authoritative; no equivalence or role inference.

    Names and notes from legacy records are deliberately omitted from the export.
    A legacy organization record is a reference, not a legal-entity assertion.
    Legacy hierarchy and source-verification decisions require human review.
    """
    errors = validate_registry(data, ledger)
    if errors:
        raise ValueError('; '.join(errors))
    aliases, kinds, _, _ = registry_index(data, ledger)
    active = {r['locator']: r for r in ledger['entries'] if r['status'] == 'active'}
    records = {name: [] for name in MIGRATION_ORDER}
    reviews = {'unverified_sources': [], 'legacy_structure': [],
               'possible_name_collisions': [], 'legacy_role_rows': []}
    names, legacy_seen, pending = {}, set(), {}

    def exact(locator, native):
        row = active.get(locator)
        if not row or native not in row['aliases'] or aliases.get(native) != row['uid']:
            raise ValueError(f'unresolved source identity: {locator}')
        return row['uid']

    def add_node(uid, kind, source, **fields):
        if uid in pending:
            raise ValueError(f'duplicate source identity: {uid}')
        pending[uid] = dict(uid=uid, kind=kind, source_ref=source, **fields)

    def ref(value):
        if value is None:
            return None
        if value not in aliases:
            raise ValueError(f'unresolved reference: {value}')
        return aliases[value]

    def add_aliases(uid, locator):
        # The ledger's exact aliases are the only accepted identity aliases.
        for key in active[locator]['aliases']:
            if key.startswith('OIH-'):
                raise ValueError(f'alias collides with reserved UID namespace: {locator}')
            records['aliases'].append(dict(alias=key, node_uid=uid))

    for path, (collection, kind) in LEGACY_SOURCES.items():
        rows = sources[path][collection]
        if not isinstance(rows, list):
            raise ValueError(f'invalid source collection: {path}')
        for row in rows:
            native = row['id']
            if kind == 'agent_definition' and not native.startswith('agent-'):
                continue
            if kind == 'agent_definition' and row.get('kind') != 'ai_agent':
                raise ValueError(f'agent component kind mismatch: {native}')
            locator = f'record:{path}#{collection}/{native}'
            uid = exact(locator, native)
            if kinds.get(uid) != kind:
                raise ValueError(f'legacy identity kind mismatch: {locator}')
            legacy_seen.add(uid)
            add_node(uid, kind, locator)
            add_aliases(uid, locator)
            if path == 'registry/companies.yaml':
                records['company_scopes'].append(dict(company_uid=uid, native_id=native))
            if kind != 'agent_definition' and (not row.get('verified_at') or row.get('status') in ('candidate','seeded','unknown','unverified')):
                reviews['unverified_sources'].append(uid)
            if kind == 'organization':
                name = row.get('name')
                if name:
                    norm = ' '.join(unicodedata.normalize('NFKC', name).casefold().split())
                    names.setdefault(norm, []).append(uid)
                parent = row.get('parent_org_id') or row.get('parent_own_company_id') or row.get('parent')
                unit_type = row.get('unit_type')
                if parent or unit_type not in (None, 'legal_entity'):
                    reviews['legacy_structure'].append(dict(uid=uid, parent_native_id=parent, unit_type=unit_type))
    if legacy_seen != set(legacy_index(ledger)):
        raise ValueError('legacy ledger and source inventory differ')
    reviews['possible_name_collisions'] = sorted(sorted(set(group)) for group in names.values() if len(set(group)) > 1)
    for row in sources['registry/party-roles.yaml']['party_roles']:
        native = row['id']
        uid = exact(f'record:registry/party-roles.yaml#party_roles/{native}', native)
        reviews['legacy_role_rows'].append(uid)

    for collection, kind in COLLECTION_KINDS.items():
        for row in data[collection]:
            key = row['id']
            locator = f'record:{REGISTRY_PATH}#{collection}/{key}'
            uid = exact(locator, key)
            fields = {}
            for field in ('parent_id','function_id','definition_id','accountable_party_id'):
                if field in row:
                    fields[field.replace('_id','_uid')] = ref(row[field])
            if 'context_kind' in row:
                fields['context_kind'] = row['context_kind']
            # Shared vocabulary labels are non-sensitive; other names remain in source.
            if collection in ('functions','role_definitions'):
                fields['name'] = row['label']
            add_node(uid, kind, locator, **fields)
            add_aliases(uid, locator)
            if collection == 'role_definitions':
                records['role_definitions'].append(dict(role_uid=uid, role_code=key,
                    subject_kinds=row['subject_kinds'], scope_kinds=row['scope_kinds']))
            elif collection == 'assignments':
                records['role_assignments'].append(dict(assignment_uid=uid,
                    **{f.replace('_id','_uid'): ref(row[f]) for f in
                    ('subject_id','role_id','scope_id','counterparty_id','own_company_id')}))
            elif collection == 'revisions':
                records['role_revisions'].append(dict(revision_uid=uid,
                    assignment_uid=ref(row['assignment_id']),
                    **{f: row[f] for f in ('revision_no','valid_from','valid_to','recorded_at','status','evidence_ref')}))
    emitted = set()
    while pending:
        ready = [uid for uid, row in pending.items()
                 if all(row.get(field) is None or row[field] in emitted for field in
                        ('parent_uid','function_uid','definition_uid','accountable_party_uid'))]
        if not ready:
            raise ValueError('unresolved or cyclic dependency in node materialization')
        for uid in sorted(ready):
            records['nodes'].append(pending.pop(uid))
            emitted.add(uid)
    for table, field in [('aliases','alias'),('company_scopes','company_uid'),
                         ('role_definitions','role_uid'),('role_assignments','assignment_uid')]:
        records[table].sort(key=lambda row: row[field])
    records['role_revisions'].sort(key=lambda row: (row['assignment_uid'],row['revision_no']))
    reviews['unverified_sources'].sort()
    reviews['legacy_structure'].sort(key=lambda row: row['uid'])
    reviews['legacy_role_rows'].sort()
    counts = {table: len(rows) for table, rows in records.items()}
    counts.update(legacy_organizations=sum(kinds[uid]=='organization' for uid in legacy_seen),
                  legacy_people=sum(kinds[uid]=='person' for uid in legacy_seen),
                  agent_definitions=sum(kinds[uid]=='agent_definition' for uid in legacy_seen),
                  units=len(data['units']), functions=len(data['functions']))
    digest = hashlib.sha256(json.dumps({'records':records,'reviews':reviews},
        sort_keys=True, ensure_ascii=False, separators=(',',':')).encode('utf-8')).hexdigest()
    return dict(status='review_required', writes_performed=False,
                insert_order=MIGRATION_ORDER[:], counts=counts,
                reviews=reviews, records=records, plan_sha256=digest)


def load_legacy_sources(root=ROOT):
    return {path: yaml.safe_load((root/path).read_text(encoding='utf-8'))
            for path in [*LEGACY_SOURCES, 'registry/party-roles.yaml']}


def registry_main():
    parser = argparse.ArgumentParser(description='Validate contextual party catalogue')
    parser.add_argument('--base-ref')
    parser.add_argument('--officeholders', metavar='POST_ID')
    parser.add_argument('--valid-on')
    parser.add_argument('--known-at')
    parser.add_argument('--migration-plan', action='store_true', help='print a read-only candidate plan')
    parser.add_argument('--summary', action='store_true', help='omit candidate row payload from migration plan')
    args = parser.parse_args()
    data = json.loads((ROOT / REGISTRY_PATH).read_text(encoding='utf-8'))
    ledger = json.loads((ROOT / 'registry/identifiers.json').read_text(encoding='utf-8'))
    errors = validate_registry(data, ledger)
    if not errors and args.base_ref:
        tracked = subprocess.check_output(['git', 'ls-tree', '--name-only', args.base_ref, '--', REGISTRY_PATH], cwd=ROOT, text=True)
        if tracked.strip():
            old = subprocess.check_output(['git', 'show', f'{args.base_ref}:{REGISTRY_PATH}'], cwd=ROOT, text=True)
            errors.extend(validate_registry_history(data, json.loads(old)))
    if errors:
        print('\n'.join(errors))
        return 1
    sources = json.loads((ROOT / OFFICEHOLDER_SOURCE_PATH).read_text(encoding='utf-8'))
    errors = validate_officeholder_evidence(data, ledger, sources)
    if errors:
        print('\n'.join(errors))
        return 1
    if args.officeholders:
        if not args.valid_on or not args.known_at:
            parser.error('--officeholders requires --valid-on and --known-at')
        try:
            rows = officeholders_as_of(data, ledger, sources, args.officeholders, args.valid_on, args.known_at)
        except ValueError as exc:
            print(str(exc))
            return 1
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    if args.migration_plan:
        try:
            plan = migration_plan(data, ledger, load_legacy_sources())
        except (ValueError, KeyError, TypeError) as exc:
            print(f'MIGRATION PLAN ERROR: {exc}')
            return 1
        if args.summary:
            plan = {k: v for k, v in plan.items() if k not in ('records','reviews')}
        print(json.dumps(plan, sort_keys=True, indent=2))
        return 0
    print('CONTEXTUAL REGISTRY OK (identity references and role history; no access grant)')
    return 0


if __name__ == '__main__':
    raise SystemExit(registry_main())
