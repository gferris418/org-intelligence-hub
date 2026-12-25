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


def registry_main():
    parser = argparse.ArgumentParser(description='Validate contextual party catalogue')
    parser.add_argument('--base-ref')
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
    print('CONTEXTUAL REGISTRY OK (identity references and role history; no access grant)')
    return 0


if __name__ == '__main__':
    raise SystemExit(registry_main())
