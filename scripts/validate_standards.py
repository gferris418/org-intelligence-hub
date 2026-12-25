"""Validate proposed standards and profiles; never infer applicability."""
import json
from pathlib import Path

import jsonschema
import yaml


def validate_catalogue(data, classifications, taxonomy, schema):
    validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
    validator.check_schema(schema)
    errors = [f"schema {e.json_path}: {e.message}" for e in validator.iter_errors(data)]
    if errors:
        return sorted(errors)
    classification_ids = {r['id'] for r in classifications['standards']}
    ids, editions, profiles = set(), set(), set()
    for row in data['standards']:
        key = row['id']
        edition = tuple(row[k].strip().casefold() for k in ('authority', 'reference', 'edition'))
        if key in ids:
            errors.append(f'duplicate standard ID: {key}')
        if key in classification_ids:
            errors.append(f'duplicate classification identity: {key}')
        if edition in editions:
            errors.append(f'duplicate edition: {key}')
        ids.add(key)
        editions.add(edition)
    for row in data['profiles']:
        key = row['id']
        if key in profiles:
            errors.append(f'duplicate profile: {key}')
        profiles.add(key)
        for ref in row['standard_ids']:
            if ref not in ids:
                errors.append(f'{key}: unknown standard {ref}')
        for ref in row['classification_refs']:
            if ref not in classification_ids:
                errors.append(f'{key}: unknown classification {ref}')
        for facet in ('sectors', 'industries', 'domains'):
            known = {r['slug'] for r in taxonomy[facet] if r.get('status') != 'deprecated'} - {'unclassified'}
            for slug in row[facet]:
                if slug not in known:
                    errors.append(f'{key}: unknown {facet} {slug}')
    return sorted(errors)


def main():
    root = Path(__file__).resolve().parents[1]
    def read_json(path):
        return json.loads((root / path).read_text(encoding='utf-8'))
    def read_yaml(path):
        return yaml.safe_load((root / path).read_text(encoding='utf-8'))
    errors = validate_catalogue(read_json('catalog/enterprise-standards.json'), read_yaml('catalog/classifications/standards-registry.yaml'), read_yaml('registry/taxonomy.yaml'), read_json('schemas/enterprise-standards.schema.json'))
    if errors:
        print('\n'.join(errors))
        return 1
    print('ENTERPRISE STANDARDS AND PROFILES OK (proposal metadata only)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
