# Framework: Universal identification

Apply master data management, entity resolution, party-role separation, configuration management and referential integrity. Identity is independent of display name, storage location, lifecycle and authorization. The accepted additive architectural decision and its alternatives, consequences and reconsideration triggers are recorded in [identifier governance](../policies/identifier-governance.md#architectural-decision-why-additive-rather-than-replacement). Use universal IDs for cross-resource discovery, native IDs for existing source contracts, and do not rewrite any frozen UIDs when the allocator evolves.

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
3. PHA-73: extend explicit selectors to remaining independently managed nested and register objects; reconcile ambiguous cross-catalog roles and identities. Use stable explicit keys, never list positions or mutable labels as a new object's permanent identity.
4. PHA-74: design reviewed Neon, SharePoint and Linear adapters and graph retrieval while preserving source-of-truth, native permissions and confidentiality. External writes remain separately gated.

Do not mistake initial declared coverage for all external resources. See policies/identifier-governance.md and Linear PHA-71.

## Nested resource resolution

Resolve an outcome workflow step using `python scripts/validate_ids.py resolve outcome-step:overnight-email-sync:receive-email`. For real register records, use their existing OPP-, DEC-, FCST-, LL- or PRJ- identifier; project plan representations resolve via project-plan:PRJ-ID. Physical artifacts keep their own path-based locators and independent UIDs. Add explicit stable step keys when defining a new workflow; never repurpose a retired key or use execution order as identity. Any additions still require an approved proposal and green CI.
