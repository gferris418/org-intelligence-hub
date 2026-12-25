"""PHA-94: typed evidence intake. No persistence, role inference or permissions."""
import argparse
import json
from datetime import date, datetime
from pathlib import Path

import jsonschema
import yaml

if __package__:
    from .validate_metadata import intake_format_checker
else:
    from validate_metadata import intake_format_checker

ROOT = Path(__file__).resolve().parents[1]
TEXT = {'type': 'string', 'minLength': 1, 'pattern': r'\S'}
DAY = {'type': 'string', 'format': 'date'}
STAMP = {'type': 'string', 'format': 'date-time'}
NULL_DAY = {'anyOf': [DAY, {'type': 'null'}]}


def obj(required, properties):
    return dict(type='object', required=required, properties=properties, additionalProperties=False)


EVIDENCE = obj(['source_ref', 'captured_at', 'provenance_tier'], dict(
    source_ref=TEXT, captured_at=STAMP, provenance_tier={'enum': ['verified', 'reported', 'inferred']}))
SCHEMA = {'$schema': 'https://json-schema.org/draft/2020-12/schema', **obj(
    ['subject_uid', 'predicate', 'object_uid', 'qualifiers', 'jurisdiction_ref',
     'valid_from', 'valid_to', 'end_state', 'recorded_at', 'status', 'evidence'], dict(
        subject_uid=TEXT, object_uid=TEXT, jurisdiction_ref=TEXT,
        predicate={'enum': ['sector_participation', 'government_mandate', 'appointment', 'professional_function']},
        qualifiers={'type': 'object'}, valid_from=NULL_DAY, valid_to=NULL_DAY,
        end_state={'enum': ['unknown', 'ongoing', 'ended']}, ongoing_checked_on=DAY,
        recorded_at=STAMP, status={'enum': ['candidate', 'confirmed', 'conflicting']},
        evidence={'type': 'array', 'items': EVIDENCE, 'minItems': 1}))}
RULES = {
    'sector_participation': ({'organization', 'unit', 'person'}, {'sector', 'domain', 'industry'},
        obj(['participation'], {'participation': {'enum': ['operator', 'supplier', 'regulator', 'research', 'training', 'representation', 'service_provider']}})),
    'government_mandate': ({'organization', 'unit'}, {'sector', 'domain', 'industry'},
        obj(['mandate_kind', 'legal_basis_ref', 'function_uid'], dict(
            mandate_kind={'enum': ['policy', 'regulation', 'inspection', 'licensing', 'promotion', 'administration']}, legal_basis_ref=TEXT, function_uid=TEXT))),
    'appointment': ({'person'}, {'position'}, obj(['appointment_kind'],
        {'appointment_kind': {'enum': ['substantive', 'acting', 'interim', 'unknown']}})),
    'professional_function': ({'person'}, {'function'}, obj([], {})),
}


def stamp(value):
    return datetime.fromisoformat(value.upper().replace('Z', '+00:00'))


def validate_assertion(row, kinds):
    checker = intake_format_checker()
    errors = [f'{e.json_path}: {e.message}' for e in jsonschema.Draft202012Validator(SCHEMA, format_checker=checker).iter_errors(row)]
    if errors:
        return sorted(errors)
    subjects, objects, schema = RULES[row['predicate']]
    errors.extend(f'qualifiers: {e.message}' for e in jsonschema.Draft202012Validator(schema, format_checker=checker).iter_errors(row['qualifiers']))
    if errors:
        return sorted(errors)
    if kinds.get(row['subject_uid']) not in subjects or kinds.get(row['object_uid']) not in objects:
        errors.append('unresolved or incompatible subject/object kind')
    if row['predicate'] == 'government_mandate' and kinds.get(row['qualifiers'].get('function_uid')) != 'function':
        errors.append('mandate requires registered function')
    start, end = row['valid_from'], row['valid_to']
    if start and end and date.fromisoformat(end) <= date.fromisoformat(start):
        errors.append('invalid half-open effective interval')
    if (end is not None) != (row['end_state'] == 'ended'):
        errors.append('end state and effective end disagree')
    checked = row.get('ongoing_checked_on')
    if (checked is not None) != (row['end_state'] == 'ongoing'):
        errors.append('ongoing state requires affirmative check date; unknown is not ongoing')
    known = stamp(row['recorded_at'])
    if checked and (date.fromisoformat(checked) > known.date() or (start and checked < start)):
        errors.append('invalid ongoing check date')
    if any(stamp(e['captured_at']) > known for e in row['evidence']):
        errors.append('evidence capture follows recorded time')
    if row['status'] == 'confirmed' and not any(e['provenance_tier'] == 'verified' for e in row['evidence']):
        errors.append('confirmed assertion needs verified evidence designation')
    return sorted(set(errors))


def load_kinds(root):
    if __package__:
        from .party_context import registry_index, validate_registry
    else:
        from party_context import registry_index, validate_registry
    ledger = json.loads((root / 'registry/identifiers.json').read_text(encoding='utf-8'))
    parties = json.loads((root / 'catalog/contextual-parties.json').read_text(encoding='utf-8'))
    errors = validate_registry(parties, ledger)
    if errors:
        raise ValueError('; '.join(errors))
    _, kinds, _, errors = registry_index(parties, ledger)
    if errors:
        raise ValueError('; '.join(errors))
    taxonomy = yaml.safe_load((root / 'registry/taxonomy.yaml').read_text(encoding='utf-8'))
    allowed = {f'record:registry/taxonomy.yaml#{collection}/{term["slug"]}': kind
               for collection, kind in [('sectors', 'sector'), ('domains', 'domain'), ('industries', 'industry')]
               for term in taxonomy[collection] if term['status'] in ('active', 'provisional') and term['slug'] != 'unclassified'}
    kinds.update({r['uid']: allowed[r['locator']] for r in ledger['entries']
                  if r['status'] == 'active' and r['locator'] in allowed})
    return kinds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path)
    args = parser.parse_args()
    jsonschema.Draft202012Validator.check_schema(SCHEMA)
    for _, _, schema in RULES.values():
        jsonschema.Draft202012Validator.check_schema(schema)
    if args.input:
        errors = validate_assertion(json.loads(args.input.read_text(encoding='utf-8')), load_kinds(ROOT))
        if errors:
            print('\n'.join(errors))
            return 1
    print('TYPED INTELLIGENCE INTAKE OK (no factual verification or writes)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
