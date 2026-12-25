"""PHA-94/99: typed intake, canonical assertion history and evidence-backed retrieval."""
import argparse
import json
import subprocess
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
        predicate={'enum': ['sector_participation', 'government_mandate', 'appointment', 'professional_function', 'economic_activity', 'occupation_classification', 'government_function_classification']},
        qualifiers={'type': 'object'}, valid_from=NULL_DAY, valid_to=NULL_DAY,
        end_state={'enum': ['unknown', 'ongoing', 'ended']}, ongoing_checked_on=DAY,
        recorded_at=STAMP, status={'enum': ['candidate', 'confirmed', 'conflicting', 'retracted']},
        evidence={'type': 'array', 'items': EVIDENCE, 'minItems': 1}))}
RULES = {
    'sector_participation': ({'organization', 'unit', 'person'}, {'sector', 'domain', 'industry'},
        obj(['participation'], {'participation': {'enum': ['operator', 'supplier', 'regulator', 'research', 'training', 'representation', 'service_provider']}})),
    'government_mandate': ({'organization', 'unit'}, {'sector', 'domain', 'industry'},
        obj(['mandate_kind', 'legal_basis_ref', 'function_uid'], dict(
            mandate_kind={'enum': ['policy', 'regulation', 'inspection', 'licensing', 'promotion', 'administration']}, legal_basis_ref=TEXT, function_uid=TEXT, mandate_scope=TEXT))),
    'appointment': ({'person'}, {'position'}, obj(['appointment_kind'],
        {'appointment_kind': {'enum': ['substantive', 'acting', 'interim', 'unknown']}})),
    'professional_function': ({'person'}, {'function'}, obj([], {})),
    'economic_activity': ({'organization', 'unit'}, {'economic_activity_code'},
        obj(['activity_role'], {'activity_role': {'enum': ['primary', 'secondary', 'unspecified']}})),
    'occupation_classification': ({'person', 'position'}, {'occupation_code'}, obj([], {})),
    'government_function_classification': ({'organization', 'unit'}, {'government_function_code'}, obj([], {})),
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



REFERENCE_PATH = 'catalog/classifications/reference-codes.json'
STANDARDS_PATH = 'catalog/classifications/standards-registry.yaml'
CODE_KINDS = {'ISIC_REV5': 'economic_activity_code',
              'ISCO_08': 'occupation_code', 'COFOG_1999': 'government_function_code'}


def load_reference_codes(root):
    """Resolve only reviewed, exact edition-specific codes, never inferred crosswalks."""
    data = json.loads((root / REFERENCE_PATH).read_text(encoding='utf-8'))
    schema = obj(['schema_version', 'coverage', 'codes'], dict(
        schema_version={'const': 1}, coverage={'const': 'selected_codes_only'},
        codes={'type': 'array', 'minItems': 1, 'items': obj(
            ['id','standard_code','standard_uid','code','label','level','source_url','verified_on'],
            dict(id=TEXT, standard_code={'enum': sorted(CODE_KINDS)}, standard_uid=TEXT,
                 code=TEXT, label=TEXT, level={'enum': ['section','division','group','class',
                     'major_group','sub_major_group','minor_group','unit_group']},
                 source_url={'type':'string','pattern':r'^https://\S+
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
    for row in load_reference_codes(root).values():
        kinds[row['uid']] = CODE_KINDS[row['standard_code']]
    return kinds



REGISTRY_PATH = 'catalog/intelligence-assertions.json'
REGISTRY_SCHEMA_PATH = 'schemas/intelligence-assertions.schema.json'
IDENTITY_FIELDS = ('subject_uid', 'predicate', 'object_uid', 'qualifiers', 'jurisdiction_ref')


def validate_assertion_registry(data, ledger, kinds, previous=None):
    """Check immutable assertion keys, registered evidence and revision history."""
    schema = json.loads((ROOT / REGISTRY_SCHEMA_PATH).read_text(encoding='utf-8'))
    checker = intake_format_checker()
    errors = [f'{e.json_path}: {e.message}' for e in
              jsonschema.Draft202012Validator(schema, format_checker=checker).iter_errors(data)]
    if errors:
        return sorted(errors)
    active = {r['locator']: r for r in ledger['entries'] if r['status'] == 'active'}
    registered_sources = set()
    for collection in ('sources', 'assertions', 'revisions'):
        seen = set()
        for row in data[collection]:
            key = row['id']
            if key in seen:
                errors.append(f'duplicate {collection} ID: {key}')
            seen.add(key)
            entry = active.get(f'record:{REGISTRY_PATH}#{collection}/{key}')
            if entry is None or key not in entry['aliases']:
                errors.append(f'unregistered {collection} record: {key}')
            elif collection == 'sources':
                registered_sources.add(entry['uid'])
        if previous:
            old = {row['id']: row for row in previous.get(collection, [])}
            new = {row['id']: row for row in data[collection]}
            for key, row in old.items():
                if new.get(key) != row:
                    errors.append(f'historical {collection} record changed or removed: {key}')

    for source in data['sources']:
        if (source['source_date'] is None) != (source['date_kind'] == 'unknown'):
            errors.append(f"{source['id']}: source date and date kind disagree")
    if len({source['url'] for source in data['sources']}) != len(data['sources']):
        errors.append('duplicate exact source URL; reuse the existing source identity')

    identities = {row['id']: row for row in data['assertions']}
    identity_keys = set()
    grouped = {key: [] for key in identities}
    for key, row in identities.items():
        fingerprint = json.dumps({field: row[field] for field in IDENTITY_FIELDS}, sort_keys=True)
        if fingerprint in identity_keys:
            errors.append(f'{key}: duplicate assertion identity; append a revision instead')
        identity_keys.add(fingerprint)
        if row['predicate'] == 'appointment':
            errors.append(f'{key}: appointments belong in the contextual assignment register')
        if row['predicate'] == 'government_mandate':
            basis = row['qualifiers'].get('legal_basis_ref')
            if not isinstance(basis, str) or basis not in registered_sources or not row['qualifiers'].get('mandate_scope'):
                errors.append(f'{key}: mandate requires registered legal basis and explicit scope')
    for revision in data['revisions']:
        key = revision['assertion_id']
        if key not in identities:
            errors.append(f"{revision['id']}: unknown assertion identity")
            continue
        grouped[key].append(revision)
        row = {field: identities[key][field] for field in IDENTITY_FIELDS}
        row.update({k:v for k,v in revision.items() if k not in ('id', 'assertion_id', 'revision_no')})
        errors.extend(f"{revision['id']}: {e}" for e in validate_assertion(row, kinds))
        refs = {e['source_ref'] for e in revision['evidence']}
        if not refs <= registered_sources:
            errors.append(f"{revision['id']}: evidence must reference a registered source UID")
        if row['predicate'] == 'government_mandate':
            basis = row['qualifiers'].get('legal_basis_ref')
            if not isinstance(basis, str) or basis not in refs:
                errors.append(f"{revision['id']}: legal basis must be included in evidence")
    for key, revisions in grouped.items():
        ordered = sorted(revisions, key=lambda r: r['revision_no'])
        if not ordered or [r['revision_no'] for r in ordered] != list(range(1, len(ordered) + 1)):
            errors.append(f'{key}: missing or noncontiguous revision sequence')
        times = [stamp(r['recorded_at']) for r in ordered]
        if any(b <= a for a,b in zip(times, times[1:])):
            errors.append(f'{key}: recorded timestamps must strictly increase')
    return sorted(set(errors))


def assertions_as_of(data, known_at, *, valid_on=None, subject_uid=None,
                     object_uid=None, predicate=None, jurisdiction_ref=None):
    """Select latest known revision; preserve uncertainty, never infer present facts."""
    known = stamp(known_at)
    day = date.fromisoformat(valid_on) if valid_on is not None else None
    latest = {}
    for r in data['revisions']:
        if stamp(r['recorded_at']) <= known:
            key = r['assertion_id']
            if key not in latest or r['revision_no'] > latest[key]['revision_no']:
                latest[key] = r
    filters = dict(subject_uid=subject_uid, object_uid=object_uid, predicate=predicate,
                   jurisdiction_ref=jurisdiction_ref)
    results = []
    for row in sorted(data['assertions'], key=lambda r: r['id']):
        r = latest.get(row['id'])
        if not r or r['status'] == 'retracted' or any(
                value is not None and row[field] != value for field,value in filters.items()):
            continue
        start = date.fromisoformat(r['valid_from']) if r['valid_from'] else None
        end = date.fromisoformat(r['valid_to']) if r['valid_to'] else None
        temporal_status = 'not_requested'
        if day is not None:
            if (start and day < start) or (end and day >= end):
                continue
            checked = r.get('ongoing_checked_on')
            temporal_status = 'supported' if start and (
                end is not None or (r['end_state'] == 'ongoing' and checked
                                    and day <= date.fromisoformat(checked))) else 'uncertain'
        results.append({'assertion': row, 'revision': r, 'temporal_status': temporal_status})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--base-ref', help='verify append-only registry against this Git revision')
    parser.add_argument('--classification', nargs=2, metavar=('EDITION', 'CODE'), help='exact reviewed classification lookup')
    parser.add_argument('--known-at', help='read-only as-of query (ISO-8601 timestamp)')
    parser.add_argument('--valid-on', help='optional effective date, ISO-8601')
    parser.add_argument('--subject-uid')
    parser.add_argument('--object-uid')
    parser.add_argument('--predicate', choices=sorted(RULES))
    parser.add_argument('--jurisdiction-ref')
    args = parser.parse_args()
    jsonschema.Draft202012Validator.check_schema(SCHEMA)
    for _, _, schema in RULES.values():
        jsonschema.Draft202012Validator.check_schema(schema)
    if args.classification:
        try:
            print(json.dumps(classification_reference(load_reference_codes(ROOT), *args.classification), ensure_ascii=False, indent=2))
        except ValueError as exc:
            print(str(exc))
            return 1
        return 0
    if args.input:
        errors = validate_assertion(json.loads(args.input.read_text(encoding='utf-8')), load_kinds(ROOT))
        if errors:
            print('\n'.join(errors))
            return 1
    else:
        schema = json.loads((ROOT / REGISTRY_SCHEMA_PATH).read_text(encoding='utf-8'))
        jsonschema.Draft202012Validator.check_schema(schema)
        data = json.loads((ROOT / REGISTRY_PATH).read_text(encoding='utf-8'))
        ledger = json.loads((ROOT / 'registry/identifiers.json').read_text(encoding='utf-8'))
        previous = None
        if args.base_ref:
            tracked = subprocess.check_output(['git', 'ls-tree', '--name-only', args.base_ref, '--', REGISTRY_PATH], cwd=ROOT, text=True)
            if tracked.strip():
                previous = json.loads(subprocess.check_output(['git', 'show', f'{args.base_ref}:{REGISTRY_PATH}'], cwd=ROOT, text=True))
        errors = validate_assertion_registry(data, ledger, load_kinds(ROOT), previous)
        if errors:
            print('\n'.join(errors))
            return 1
        if args.known_at:
            results = assertions_as_of(data, args.known_at, valid_on=args.valid_on,
                subject_uid=args.subject_uid, object_uid=args.object_uid,
                predicate=args.predicate, jurisdiction_ref=args.jurisdiction_ref)
            uid_by_locator = {r['locator']: r['uid'] for r in ledger['entries'] if r['status'] == 'active'}
            sources = {uid_by_locator[f"record:{REGISTRY_PATH}#sources/{s['id']}"]: s
                       for s in data['sources']}
            parties = json.loads((ROOT / 'catalog/contextual-parties.json').read_text(encoding='utf-8'))
            labels = {}
            for collection in ('organizations', 'people', 'units', 'positions', 'functions'):
                for row in parties[collection]:
                    key = uid_by_locator.get(f"record:catalog/contextual-parties.json#{collection}/{row['id']}")
                    labels[key] = row.get('name', row.get('label'))
            for result in results:
                result['subject_label'] = labels.get(result['assertion']['subject_uid'])
                result['sources'] = [
                    {'uid': e['source_ref'], **sources[e['source_ref']],
                     'captured_at': e['captured_at'], 'provenance_tier': e['provenance_tier']}
                    for e in result['revision']['evidence']]
            print(json.dumps(results, ensure_ascii=False, indent=2))
            return 0
    print('INTELLIGENCE ASSERTIONS OK (structural validation, not independent factual verification)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
}, verified_on=DAY))}))
    errors = sorted(e.message for e in jsonschema.Draft202012Validator(
        schema, format_checker=intake_format_checker()).iter_errors(data))
    if errors:
        raise ValueError('; '.join(errors))
    ledger = json.loads((root / 'registry/identifiers.json').read_text(encoding='utf-8'))
    active = {r['locator']: r for r in ledger['entries'] if r['status'] == 'active'}
    standards = yaml.safe_load((root / STANDARDS_PATH).read_text(encoding='utf-8'))['standards']
    standard_ids = {s['id'] for s in standards}
    result = {}
    patterns = {
        'ISIC_REV5': {'section': r'[A-Z]', 'division':r'[0-9]{2}', 'group':r'[0-9]{3}', 'class':r'[0-9]{4}'},
        'ISCO_08': {'major_group':r'[0-9]', 'sub_major_group':r'[0-9]{2}',
                    'minor_group':r'[0-9]{3}', 'unit_group':r'[0-9]{4}'},
        'COFOG_1999': {'division':r'[0-9]{2}', 'group':r'[0-9]{2}\.[0-9]',
                       'class':r'[0-9]{2}\.[0-9]\.[0-9]'}}
    import re
    for row in data['codes']:
        edition, code = row['standard_code'], row['code']
        key = (edition, code)
        if row['id'] != edition + ':' + code or key in result:
            raise ValueError(f"duplicate or noncanonical classification key: {row['id']}")
        pattern = patterns[edition].get(row['level'])
        if pattern is None or not re.fullmatch(pattern, code):
            raise ValueError(f"invalid classification level/code: {row['id']}")
        standard = active.get(f"record:{STANDARDS_PATH}#standards/{edition}")
        entry = active.get(f"record:{REFERENCE_PATH}#codes/{row['id']}")
        if edition not in standard_ids or not standard or standard['uid'] != row['standard_uid']:
            raise ValueError(f"unregistered classification edition: {edition}")
        if not entry or ('classification:reference:' + row['id']) not in entry['aliases']:
            raise ValueError(f"unregistered classification code: {row['id']}")
        result[key] = dict(row, uid=entry['uid'])
    return result


def classification_reference(references, standard_code, code):
    """Fail on missing edition/code pairs, including unloaded valid codes."""
    try:
        return references[(standard_code, code)]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"classification code not in reviewed subset: {standard_code}:{code}") from exc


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



REGISTRY_PATH = 'catalog/intelligence-assertions.json'
REGISTRY_SCHEMA_PATH = 'schemas/intelligence-assertions.schema.json'
IDENTITY_FIELDS = ('subject_uid', 'predicate', 'object_uid', 'qualifiers', 'jurisdiction_ref')


def validate_assertion_registry(data, ledger, kinds, previous=None):
    """Check immutable assertion keys, registered evidence and revision history."""
    schema = json.loads((ROOT / REGISTRY_SCHEMA_PATH).read_text(encoding='utf-8'))
    checker = intake_format_checker()
    errors = [f'{e.json_path}: {e.message}' for e in
              jsonschema.Draft202012Validator(schema, format_checker=checker).iter_errors(data)]
    if errors:
        return sorted(errors)
    active = {r['locator']: r for r in ledger['entries'] if r['status'] == 'active'}
    registered_sources = set()
    for collection in ('sources', 'assertions', 'revisions'):
        seen = set()
        for row in data[collection]:
            key = row['id']
            if key in seen:
                errors.append(f'duplicate {collection} ID: {key}')
            seen.add(key)
            entry = active.get(f'record:{REGISTRY_PATH}#{collection}/{key}')
            if entry is None or key not in entry['aliases']:
                errors.append(f'unregistered {collection} record: {key}')
            elif collection == 'sources':
                registered_sources.add(entry['uid'])
        if previous:
            old = {row['id']: row for row in previous.get(collection, [])}
            new = {row['id']: row for row in data[collection]}
            for key, row in old.items():
                if new.get(key) != row:
                    errors.append(f'historical {collection} record changed or removed: {key}')

    for source in data['sources']:
        if (source['source_date'] is None) != (source['date_kind'] == 'unknown'):
            errors.append(f"{source['id']}: source date and date kind disagree")
    if len({source['url'] for source in data['sources']}) != len(data['sources']):
        errors.append('duplicate exact source URL; reuse the existing source identity')

    identities = {row['id']: row for row in data['assertions']}
    identity_keys = set()
    grouped = {key: [] for key in identities}
    for key, row in identities.items():
        fingerprint = json.dumps({field: row[field] for field in IDENTITY_FIELDS}, sort_keys=True)
        if fingerprint in identity_keys:
            errors.append(f'{key}: duplicate assertion identity; append a revision instead')
        identity_keys.add(fingerprint)
        if row['predicate'] == 'appointment':
            errors.append(f'{key}: appointments belong in the contextual assignment register')
        if row['predicate'] == 'government_mandate':
            basis = row['qualifiers'].get('legal_basis_ref')
            if not isinstance(basis, str) or basis not in registered_sources or not row['qualifiers'].get('mandate_scope'):
                errors.append(f'{key}: mandate requires registered legal basis and explicit scope')
    for revision in data['revisions']:
        key = revision['assertion_id']
        if key not in identities:
            errors.append(f"{revision['id']}: unknown assertion identity")
            continue
        grouped[key].append(revision)
        row = {field: identities[key][field] for field in IDENTITY_FIELDS}
        row.update({k:v for k,v in revision.items() if k not in ('id', 'assertion_id', 'revision_no')})
        errors.extend(f"{revision['id']}: {e}" for e in validate_assertion(row, kinds))
        refs = {e['source_ref'] for e in revision['evidence']}
        if not refs <= registered_sources:
            errors.append(f"{revision['id']}: evidence must reference a registered source UID")
        if row['predicate'] == 'government_mandate':
            basis = row['qualifiers'].get('legal_basis_ref')
            if not isinstance(basis, str) or basis not in refs:
                errors.append(f"{revision['id']}: legal basis must be included in evidence")
    for key, revisions in grouped.items():
        ordered = sorted(revisions, key=lambda r: r['revision_no'])
        if not ordered or [r['revision_no'] for r in ordered] != list(range(1, len(ordered) + 1)):
            errors.append(f'{key}: missing or noncontiguous revision sequence')
        times = [stamp(r['recorded_at']) for r in ordered]
        if any(b <= a for a,b in zip(times, times[1:])):
            errors.append(f'{key}: recorded timestamps must strictly increase')
    return sorted(set(errors))


def assertions_as_of(data, known_at, *, valid_on=None, subject_uid=None,
                     object_uid=None, predicate=None, jurisdiction_ref=None):
    """Select latest known revision; preserve uncertainty, never infer present facts."""
    known = stamp(known_at)
    day = date.fromisoformat(valid_on) if valid_on is not None else None
    latest = {}
    for r in data['revisions']:
        if stamp(r['recorded_at']) <= known:
            key = r['assertion_id']
            if key not in latest or r['revision_no'] > latest[key]['revision_no']:
                latest[key] = r
    filters = dict(subject_uid=subject_uid, object_uid=object_uid, predicate=predicate,
                   jurisdiction_ref=jurisdiction_ref)
    results = []
    for row in sorted(data['assertions'], key=lambda r: r['id']):
        r = latest.get(row['id'])
        if not r or r['status'] == 'retracted' or any(
                value is not None and row[field] != value for field,value in filters.items()):
            continue
        start = date.fromisoformat(r['valid_from']) if r['valid_from'] else None
        end = date.fromisoformat(r['valid_to']) if r['valid_to'] else None
        temporal_status = 'not_requested'
        if day is not None:
            if (start and day < start) or (end and day >= end):
                continue
            checked = r.get('ongoing_checked_on')
            temporal_status = 'supported' if start and (
                end is not None or (r['end_state'] == 'ongoing' and checked
                                    and day <= date.fromisoformat(checked))) else 'uncertain'
        results.append({'assertion': row, 'revision': r, 'temporal_status': temporal_status})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--base-ref', help='verify append-only registry against this Git revision')
    parser.add_argument('--known-at', help='read-only as-of query (ISO-8601 timestamp)')
    parser.add_argument('--valid-on', help='optional effective date, ISO-8601')
    parser.add_argument('--subject-uid')
    parser.add_argument('--object-uid')
    parser.add_argument('--predicate', choices=sorted(RULES))
    parser.add_argument('--jurisdiction-ref')
    args = parser.parse_args()
    jsonschema.Draft202012Validator.check_schema(SCHEMA)
    for _, _, schema in RULES.values():
        jsonschema.Draft202012Validator.check_schema(schema)
    if args.input:
        errors = validate_assertion(json.loads(args.input.read_text(encoding='utf-8')), load_kinds(ROOT))
        if errors:
            print('\n'.join(errors))
            return 1
    else:
        schema = json.loads((ROOT / REGISTRY_SCHEMA_PATH).read_text(encoding='utf-8'))
        jsonschema.Draft202012Validator.check_schema(schema)
        data = json.loads((ROOT / REGISTRY_PATH).read_text(encoding='utf-8'))
        ledger = json.loads((ROOT / 'registry/identifiers.json').read_text(encoding='utf-8'))
        previous = None
        if args.base_ref:
            tracked = subprocess.check_output(['git', 'ls-tree', '--name-only', args.base_ref, '--', REGISTRY_PATH], cwd=ROOT, text=True)
            if tracked.strip():
                previous = json.loads(subprocess.check_output(['git', 'show', f'{args.base_ref}:{REGISTRY_PATH}'], cwd=ROOT, text=True))
        errors = validate_assertion_registry(data, ledger, load_kinds(ROOT), previous)
        if errors:
            print('\n'.join(errors))
            return 1
        if args.known_at:
            results = assertions_as_of(data, args.known_at, valid_on=args.valid_on,
                subject_uid=args.subject_uid, object_uid=args.object_uid,
                predicate=args.predicate, jurisdiction_ref=args.jurisdiction_ref)
            uid_by_locator = {r['locator']: r['uid'] for r in ledger['entries'] if r['status'] == 'active'}
            sources = {uid_by_locator[f"record:{REGISTRY_PATH}#sources/{s['id']}"]: s
                       for s in data['sources']}
            parties = json.loads((ROOT / 'catalog/contextual-parties.json').read_text(encoding='utf-8'))
            labels = {}
            for collection in ('organizations', 'people', 'units', 'positions', 'functions'):
                for row in parties[collection]:
                    key = uid_by_locator.get(f"record:catalog/contextual-parties.json#{collection}/{row['id']}")
                    labels[key] = row.get('name', row.get('label'))
            for result in results:
                result['subject_label'] = labels.get(result['assertion']['subject_uid'])
                result['sources'] = [
                    {'uid': e['source_ref'], **sources[e['source_ref']],
                     'captured_at': e['captured_at'], 'provenance_tier': e['provenance_tier']}
                    for e in result['revision']['evidence']]
            print(json.dumps(results, ensure_ascii=False, indent=2))
            return 0
    print('INTELLIGENCE ASSERTIONS OK (structural validation, not independent factual verification)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
