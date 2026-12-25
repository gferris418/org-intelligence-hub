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
