"""Read-only intake validation; no factual verification or persistence."""
import argparse
import json
import re
from datetime import date, datetime
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / 'schemas/object-metadata.schema.json'
FACETS = {'sector': 'sectors', 'domain': 'domains', 'industry': 'industries'}



def intake_format_checker():
    """Validate intake dates without optional jsonschema format extras."""
    checker = jsonschema.FormatChecker()

    @checker.checks('date', raises=ValueError)
    def check_date(value):
        if not isinstance(value, str):
            return True
        return bool(re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value)) and bool(date.fromisoformat(value))

    @checker.checks('date-time', raises=ValueError)
    def check_timestamp(value):
        if not isinstance(value, str):
            return True
        pattern = r'[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt][0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:[Zz]|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])'
        if not re.fullmatch(pattern, value):
            return False
        return datetime.fromisoformat(value.upper().replace('Z', '+00:00')).tzinfo is not None

    return checker


def validate_metadata(data, ledger, taxonomy):
    schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
    validator = jsonschema.Draft202012Validator(schema, format_checker=intake_format_checker())
    errors = [f'{e.json_path}: {e.message}' for e in validator.iter_errors(data)]
    if errors:
        return sorted(errors)
    active = {r['uid']: r['locator'] for r in ledger['entries'] if r['status'] == 'active'}
    if data['object_uid'] not in active:
        errors.append('object_uid: unknown or inactive identity')
    for facet, collection in FACETS.items():
        field = data['facets'][facet]
        terms = {r['slug']: r for r in taxonomy[collection]}
        seen = set()
        for value in field['values']:
            uid = value['concept_uid']
            prefix = f'record:registry/taxonomy.yaml#{collection}/'
            locator = active.get(uid, '')
            term = terms.get(locator[len(prefix):]) if locator.startswith(prefix) else None
            if term is None or term['status'] not in ('active', 'provisional') or term['slug'] == 'unclassified':
                errors.append(f'{facet}: unknown, inactive, unclassified or wrong-facet concept {uid}')
            elif value['concept_version'] != term['version']:
                errors.append(f'{facet}: concept version mismatch {uid}')
            if uid in seen:
                errors.append(f'{facet}: duplicate concept {uid}')
            seen.add(uid)
            for source in value['evidence']:
                if 'source_uid' in source and source['source_uid'] not in active:
                    errors.append(f'{facet}: unknown evidence identity')
    for label in data['labels']:
        for source in label['evidence']:
            if 'source_uid' in source and source['source_uid'] not in active:
                errors.append('labels: unknown evidence identity')
    return sorted(set(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='validate one JSON intake object (no writes)')
    args = parser.parse_args()
    jsonschema.Draft202012Validator.check_schema(json.loads(SCHEMA_PATH.read_text(encoding='utf-8')))
    if args.input is not None:
        data = json.loads(args.input.read_text(encoding='utf-8'))
        ledger = json.loads((ROOT / 'registry/identifiers.json').read_text(encoding='utf-8'))
        taxonomy = yaml.safe_load((ROOT / 'registry/taxonomy.yaml').read_text(encoding='utf-8'))
        errors = validate_metadata(data, ledger, taxonomy)
        if errors:
            print('\n'.join(errors))
            return 1
    print('METADATA PROFILE OK (structural validation only; no factual verification or writes)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
