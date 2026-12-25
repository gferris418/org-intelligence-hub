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
                 source_url={'type':'string','pattern':r'^https://\S+$'}, verified_on=DAY))}))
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



PROJECTION_ORDER = ['sources', 'objects', 'reference_codes', 'assertions', 'assertion_revisions', 'revision_evidence']


def knowledge_projection(root):
    """Export a deterministic reviewed Git snapshot; never connect to a database."""
    import hashlib
    if __package__:
        from . import party_context as pc
    else:
        import party_context as pc
    def read(path):
        return json.loads((root / path).read_text(encoding='utf-8'))
    ledger = read('registry/identifiers.json')
    data = read(REGISTRY_PATH)
    parties = read(pc.REGISTRY_PATH)
    kinds = load_kinds(root)
    errors = validate_assertion_registry(data, ledger, kinds)
    errors += pc.validate_officeholder_evidence(parties, ledger, data)
    if errors:
        raise ValueError('; '.join(errors))
    plan = pc.migration_plan(parties, ledger, pc.load_legacy_sources(root))
    active = {r['locator']: r['uid'] for r in ledger['entries'] if r['status'] == 'active'}
    records = {k: [] for k in PROJECTION_ORDER}
    def uid(collection, row):
        return active[f'record:{REGISTRY_PATH}#{collection}/{row["id"]}']
    for row in data['sources']:
        records['sources'].append(dict(source_uid=uid('sources', row), **row))
    source_uids = {r['source_uid'] for r in records['sources']}
    labels = {}
    for collection in ('organizations', 'people', 'units', 'positions'):
        for row in parties[collection]:
            # Only new-model public-source labels; legacy names/notes excluded.
            if row.get('evidence_ref') in source_uids:
                key = active[f'record:{pc.REGISTRY_PATH}#{collection}/{row["id"]}']
                labels[key] = (row['name'], row['evidence_ref'])
    for n in plan['records']['nodes']:
        label, source = labels.get(n['uid'], (n.get('name'), None))
        records['objects'].append(dict(uid=n['uid'], node_uid=n['uid'], kind=n['kind'],
                                      label=label, label_source_uid=source,
                                      source_locator=n['source_ref']))
    taxonomy = yaml.safe_load((root / 'registry/taxonomy.yaml').read_text(encoding='utf-8'))
    for collection in ('sectors', 'domains', 'industries'):
        for row in taxonomy[collection]:
            loc = f'record:registry/taxonomy.yaml#{collection}/{row["slug"]}'
            key = active.get(loc)
            if kinds.get(key) in {'sector', 'domain', 'industry'}:
                records['objects'].append(dict(uid=key, node_uid=None, kind=kinds[key],
                    label=row['label'], label_source_uid=None, source_locator=loc))
    for row in load_reference_codes(root).values():
        key = row['uid']
        records['objects'].append(dict(uid=key, node_uid=None, kind=kinds[key],
            label=row['label'], label_source_uid=None,
            source_locator=f'record:{REFERENCE_PATH}#codes/{row["id"]}'))
        records['reference_codes'].append(dict(code_uid=key, **{k:v for k,v in row.items() if k != 'uid'}))
    object_uids = {r['uid'] for r in records['objects']}
    if len(object_uids) != len(records['objects']):
        raise ValueError('duplicate projected object UID')
    assertion_ids = {r['id']: uid('assertions', r) for r in data['assertions']}
    for row in data['assertions']:
        if not {row['subject_uid'], row['object_uid']} <= object_uids:
            raise ValueError('assertion references unprojected object')
        records['assertions'].append(dict(assertion_uid=assertion_ids[row['id']], **row))
    for row in data['revisions']:
        rev = uid('revisions', row)
        records['assertion_revisions'].append(dict(revision_uid=rev,
            assertion_uid=assertion_ids[row['assertion_id']],
            **{k:v for k,v in row.items() if k not in ('assertion_id','evidence')}))
        for ordinal, evidence in enumerate(row['evidence'], 1):
            records['revision_evidence'].append(dict(revision_uid=rev, ordinal=ordinal,
                source_uid=evidence['source_ref'], captured_at=evidence['captured_at'],
                provenance_tier=evidence['provenance_tier']))
    for table in PROJECTION_ORDER:
        records[table].sort(key=lambda r: json.dumps(r, sort_keys=True, ensure_ascii=False))
    digest = hashlib.sha256(json.dumps(records, sort_keys=True, ensure_ascii=False,
                                       separators=(',', ':')).encode('utf-8')).hexdigest()
    return dict(status='review_required', writes_performed=False,
                context_plan_sha256=plan['plan_sha256'], plan_sha256=digest,
                insert_order=PROJECTION_ORDER[:],
                counts={k: len(v) for k,v in records.items()}, records=records)



def materialization_sql(root):
    """Emit one SQL statement for explicit operator execution, no connection.

    Base64 encodes the validated JSON plans so labels, URLs and source text
    cannot alter SQL syntax. Use psql stdin or a reviewed file, not argv.
    """
    import base64
    if __package__:
        from . import party_context as pc
    else:
        import party_context as pc
    parties = json.loads((root / pc.REGISTRY_PATH).read_text(encoding='utf-8'))
    ledger = json.loads((root / 'registry/identifiers.json').read_text(encoding='utf-8'))
    context = pc.migration_plan(parties, ledger, pc.load_legacy_sources(root))
    knowledge = knowledge_projection(root)
    if knowledge['context_plan_sha256'] != context['plan_sha256']:
        raise ValueError('context and knowledge plans differ; use a stable checkout')
    def literal(plan):
        payload = base64.b64encode(json.dumps(plan, ensure_ascii=False,
            sort_keys=True, separators=(',', ':')).encode('utf-8')).decode('ascii')
        return "convert_from(decode('" + payload + "','base64'),'UTF8')::jsonb"
    return "SELECT oih_knowledge.materialize_snapshot(" + literal(context) + "," + literal(knowledge) + ");"



# Complete published hierarchy targets; a changed publisher edition requires
# explicit review, not a relaxed count check.
CLASSIFICATION_LEVELS = {
    'ISIC_REV5': ('section', 'division', 'group', 'class'),
    'ISCO_08': ('major_group', 'sub_major_group', 'minor_group', 'unit_group'),
    'COFOG_1999': ('division', 'group', 'class'),
}
CLASSIFICATION_COUNTS = {
    'ISIC_REV5': (22, 87, 258, 463),
    'ISCO_08': (10, 43, 130, 436),
    'COFOG_1999': (10, 69, 109),
}
CLASSIFICATION_PATTERNS = {
    'ISIC_REV5': (r'[A-V]', r'[0-9]{2}', r'[0-9]{3}', r'[0-9]{4}'),
    'ISCO_08': (r'[0-9]', r'[0-9]{2}', r'[0-9]{3}', r'[0-9]{4}'),
    'COFOG_1999': (r'(0[1-9]|10)', r'(0[1-9]|10)\.[0-9]', r'(0[1-9]|10)\.[0-9]\.[0-9]'),
}


def parse_classification_csv(text, edition):
    """Normalized UTF-8 CSV, not an unverified adapter for publisher formats."""
    import csv
    import io
    import re
    if edition not in CLASSIFICATION_LEVELS:
        raise ValueError('unsupported classification edition')
    levels = CLASSIFICATION_LEVELS[edition]
    reader = csv.DictReader(io.StringIO(text, newline=''), strict=True)
    if reader.fieldnames != ['code', 'label', 'level', 'parent_code']:
        raise ValueError('required CSV header: code,label,level,parent_code')
    rows = {}
    for raw in reader:
        if None in raw or any(v is None for v in raw.values()):
            raise ValueError('malformed classification CSV row')
        code, label, level, parent = (raw[k].strip() for k in reader.fieldnames)
        if code in rows or level not in levels or not label:
            raise ValueError(f'duplicate, missing label, or invalid level: {code}')
        rank = levels.index(level)
        if not re.fullmatch(CLASSIFICATION_PATTERNS[edition][rank], code):
            raise ValueError(f'invalid code for level: {code}')
        if bool(parent) != bool(rank):
            raise ValueError(f'invalid parent presence: {code}')
        rows[code] = dict(code=code, label=label, level=level, parent_code=parent or None)
    if not rows:
        raise ValueError('empty classification CSV')
    for row in rows.values():
        parent = row['parent_code']
        if parent is None:
            continue
        rank = levels.index(row['level'])
        if parent not in rows or rows[parent]['level'] != levels[rank - 1]:
            raise ValueError(f'missing or wrong-level parent: {row["code"]}')
        # ISIC division-to-section needs an explicit publisher relationship.
        if edition == 'ISIC_REV5' and rank == 1:
            continue
        prefix = row['code'].rsplit('.', 1)[0] if edition == 'COFOG_1999' else row['code'][:-1]
        if parent != prefix:
            raise ValueError(f'parent code mismatch: {row["code"]}')
    return sorted(rows.values(), key=lambda row: (levels.index(row['level']), row['code']))


def reconcile_classification_rows(existing, proposed, edition, standard_uid, source_url, verified_on):
    """Keep existing rows verbatim; differences are reviewed, never overwritten."""
    old = {r['code']: r for r in existing if r['standard_code'] == edition}
    result = list(existing)
    conflicts = []
    incoming = {r['code'] for r in proposed}
    for row in proposed:
        code = row['code']
        if code in old:
            prior = old[code]
            if (prior['label'], prior['level']) != (row['label'], row['level']):
                conflicts.append(dict(code=code, existing_label=prior['label'],
                    source_label=row['label'], existing_level=prior['level'], source_level=row['level']))
            continue
        result.append(dict(id=edition + ':' + code, standard_code=edition, standard_uid=standard_uid,
            code=code, label=row['label'], level=row['level'], source_url=source_url, verified_on=verified_on))
    return dict(codes=result, conflicts=conflicts, missing_existing_codes=sorted(set(old)-incoming))


def stage_classification(root, edition, normalized_bytes, publisher_bytes, source_url, verified_on):
    """Produce a review candidate and parent edges; never modify Git or Neon.

    Raw publisher bytes and normalized bytes are independently fingerprinted.
    A human must verify normalization against the source before accepting.
    """
    import hashlib
    from collections import Counter
    from urllib.parse import urlsplit
    if not publisher_bytes or urlsplit(source_url).scheme != 'https' or not urlsplit(source_url).hostname:
        raise ValueError('raw publisher file and HTTPS source URL required')
    date.fromisoformat(verified_on)
    rows = parse_classification_csv(normalized_bytes.decode('utf-8-sig'), edition)
    levels = CLASSIFICATION_LEVELS[edition]
    coverage = dict(Counter(r['level'] for r in rows))
    expected = dict(zip(levels, CLASSIFICATION_COUNTS[edition]))
    if coverage != expected:
        raise ValueError(f'classification coverage mismatch: expected {expected}, got {coverage}')
    # Every non-terminal parent must have at least one immediate child.
    parent_keys = {r['parent_code'] for r in rows if r['parent_code'] is not None}
    if any(r['level'] != levels[-1] and r['code'] not in parent_keys for r in rows):
        raise ValueError('classification coverage includes a parent without children')
    references = load_reference_codes(root)
    data = json.loads((root / REFERENCE_PATH).read_text(encoding='utf-8'))
    standard_uids = {r['standard_uid'] for (scheme, _), r in references.items() if scheme == edition}
    if len(standard_uids) != 1:
        raise ValueError('edition not uniquely registered')
    reconciled = reconcile_classification_rows(data['codes'], rows, edition, standard_uids.pop(),
                                              source_url, verified_on)
    additions = len(reconciled['codes']) - len(data['codes'])
    return dict(status='review_required', writes_performed=False, edition=edition,
        source_url=source_url, verified_on=verified_on,
        publisher_sha256=hashlib.sha256(publisher_bytes).hexdigest(),
        normalized_sha256=hashlib.sha256(normalized_bytes).hexdigest(),
        coverage=coverage, expected_coverage=expected, additions=additions,
        conflicts=reconciled['conflicts'], missing_existing_codes=reconciled['missing_existing_codes'],
        hierarchy=[dict(code=r['code'], parent_code=r['parent_code'], level=r['level']) for r in rows],
        candidate_catalogue=dict(data, codes=reconciled['codes']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--stage-classification', nargs=2, metavar=('EDITION', 'NORMALIZED_CSV'))
    parser.add_argument('--publisher-file', type=Path)
    parser.add_argument('--source-url')
    parser.add_argument('--verified-on')
    parser.add_argument('--knowledge-projection', action='store_true', help='export reviewed candidate SQL rows, no writes')
    parser.add_argument('--materialization-sql', action='store_true', help='emit reviewed import SQL without connecting to Neon')
    parser.add_argument('--summary', action='store_true', help='omit projected row data')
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
    if args.stage_classification:
        if not args.publisher_file or not args.source_url or not args.verified_on:
            parser.error('--stage-classification requires --publisher-file, --source-url and --verified-on')
        edition, normalized = args.stage_classification
        try:
            staged = stage_classification(ROOT, edition, Path(normalized).read_bytes(),
                args.publisher_file.read_bytes(), args.source_url, args.verified_on)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        if args.summary:
            staged = {k:v for k,v in staged.items() if k not in ('candidate_catalogue', 'hierarchy')}
        print(json.dumps(staged, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
    if args.materialization_sql:
        print(materialization_sql(ROOT))
        return 0
    if args.knowledge_projection:
        plan = knowledge_projection(ROOT)
        if args.summary:
            plan = {k:v for k,v in plan.items() if k != 'records'}
        print(json.dumps(plan, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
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
