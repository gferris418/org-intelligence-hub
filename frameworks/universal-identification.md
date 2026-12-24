# Framework: Universal identification

Apply master data management, entity resolution, party-role separation, configuration management and referential integrity. Identity is independent of display name, storage location, lifecycle and authorization.

| Concern | Authority |
|---|---|
| Universal serial allocation, aliases, location and structural parent | registry/identifiers.json |
| Type codes, scopes and discovery selectors | catalog/identifier-types.yaml |
| Business facts and relationships | Existing canonical registries and registers |
| Access and confidentiality | Native platform and security-approvals policy |

## Workflow

From the repository root:

```sh
python scripts/validate_ids.py check
python scripts/validate_ids.py resolve OWN-BD-ACCESS-ASIA
python scripts/validate_ids.py propose > /tmp/oih-identifier-proposal.json
python -m unittest -v scripts/test_identifiers.py
```

Stage new intended files before discovery. Proposals emit a candidate ledger without modifying the committed registry. Review removed/moved locators explicitly first. A proposal preserves all existing entries and appends new serials only. Resolve accepts an exact UID, current locator or alias and returns lifecycle metadata, not access rights.

## Implementation sequence

1. Establish immutable Git asset and declared logical record inventory with stable serials.
2. Enforce coverage and base-revision lineage in CI; regression-test duplicates, missing records, moves and retirement.
3. Extend explicit selectors to remaining nested and register objects; reconcile ambiguous cross-catalog roles and identities.
4. Add reviewed Neon, SharePoint and Linear adapters while preserving source-of-truth and native permissions.

Do not mistake initial declared coverage for all external resources. See policies/identifier-governance.md and Linear PHA-71.
