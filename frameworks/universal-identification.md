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


## Open standards and open-source adoption register (PHA-75)

Owner approved open-standards-first, open-source-preferred development on 2026-12-25. Evaluate mature releases against demonstrated needs; avoid duplicate authoritative schemas, speculative services, and unnecessary dependencies. Version checks below are dated 2026-12-25, not automatic update instructions.

| Standard or framework | Status | Scope and decision |
|---|---|---|
| JSON Schema 2020-12 / jsonschema | Implemented | Existing validation remains authoritative. |
| [JSON-LD 1.1](https://www.w3.org/TR/json-ld11/) | Internal pilot | Derived JSON-LD projection from the existing validated ledger. |
| [SKOS](https://www.w3.org/TR/skos-reference/) | Partial pilot | Explicit sector/domain/industry taxonomy aliases map to Concept, notation and ConceptScheme. Do not infer broader/narrower/equivalence from containment or general aliases. |
| [PROV-O](https://www.w3.org/TR/prov-o/) | Partial pilot | Each identity node links to a ledger-derived prov:Entity keyed by the SHA-256 of a deterministic JSON serialization. This is export provenance, not evidence of business facts. |
| [RDFLib 7.6.0](https://pypi.org/project/rdflib/7.6.0/) | Dev/CI pilot | BSD-3-Clause, Python >=3.8.1. Local parse and SPARQL test for generated JSON-LD, not a graph service. Pin stable version; PyPI release lacks provenance attestation, so review package hashes/transitive dependencies and vulnerability results before runtime adoption. |
| [LinkML 1.12.2](https://pypi.org/project/linkml/1.12.2/) | Evaluated on paper; deferred installation | Apache-2.0, Python >=3.10; YAML modelling and JSON Schema/RDF generation fit semantic modelling. Existing JSON Schema and Git remain authoritative; introducing a second editable model risks drift. Evaluate in an isolated branch with representative schema equivalence tests and dependency/licence audit before adoption. |
| [DCAT 3](https://www.w3.org/TR/vocab-dcat-3/) | Planned | Map actual approved datasets/catalogue resources, not every UID indiscriminately. Require defined metadata, access constraints and source authority. |
| [SHACL](https://www.w3.org/TR/shacl/) / pySHACL | Planned | Add graph constraints when graph-level invariants are required; compare against existing validator and test negative cases. |
| Pydantic / NetworkX | Deferred | Introduce only if typed runtime or graph analysis requirements justify them. |
| OpenLineage / OpenMetadata / OpenTelemetry | Deferred | Evaluate after real operational workloads and observability needs; avoid duplicating existing Git/Neon authority. |

### Internal semantic projection

```sh
python scripts/validate_ids.py check
python scripts/validate_ids.py semantic > /tmp/oih-identities.jsonld
python -m unittest -v scripts/test_identifiers.py
```

The semantic command runs the existing inventory validation before printing the projection. It is read-only and does not allocate, mutate, publish or sync anything. The context is embedded, with no remote context retrieval; only locally generated data is parsed by RDFLib tests. Each ledger UID maps to one provisional IRI under the reserved `https://oih.invalid/` namespace. Do not use these IRIs as external production identifiers; a durable owner-controlled namespace and migration policy require explicit approval first. The graph has identifiers, status/type, recorded structural parent, provenance and explicit taxonomy notations; it omits raw locators, most aliases, business payloads and credentials. UIDs themselves may reveal internal mnemonics: treat the entire graph as internal metadata, do not commit generated exports or share them outside authorized storage. No identity mapping grants access.

### Adoption gates

Record source, release/version, licence, maintenance, security and compatibility review; identify the problem and source-of-truth boundary; prove the feature on isolated fixtures with positive/negative tests; pin direct dependencies and review transitive dependency risks; obtain owner approval through a green PR before adoption. LinkML prototype must generate schemas preserving required fields, nullability, cardinality, patterns and immutable UID semantics without changing the existing ledger. DCAT and SHACL must have a real catalogue/graph consumer and testable constraints. External adapter deployment and production writes remain separately gated. No claim of standards certification or full semantic coverage.

## Connector and business subresources (PHA-76)

Connector instances (`INS`) and routing bindings (`BND`) use their existing explicit native IDs. A binding points to its instance, not a new provider identity; an instance belongs to its capability port or the catalogue for non-port AI routing. A configured identity does not imply an active connection, authorization or provisioned resource. Domain pack keys alias their existing logical UID. Tender lots (`LOT`), project deliverables (`DLV`) and decision evidence references (`EVD`) require stable scoped keys (`lot_id`, `deliverable_id`, `evidence_id`) in frontmatter. Use a non-sensitive key, never order, a title, URL, email or raw evidence. Resolve `lot:OPP-ID:key`, `deliverable:PRJ-ID:key`, `evidence:DEC-ID:key`. A project deliverables table is a presentation of the authoritative frontmatter entries, not an independently allocated second list. Preserve keys during reorder/edit; retire removed objects through reviewed ledger lifecycle changes. Other nested references/attributes do not automatically become identities.

LinkML 1.12.2 (Apache-2.0, Python >=3.10, PyPI release 2026-12-18 with provenance) and pySHACL 0.40.2 (published PyPI release) are candidates for isolated schema/graph compatibility evaluation. The former needs explicit null/cardinality/unknown-field parity against JSON Schema; the latter must validate representative positive and tampered RDF graphs with no network, inference or external payload. Neither installed in this slice; keep current validators authoritative. See https://pypi.org/project/linkml/1.12.2/ and https://pypi.org/project/pyshacl/0.40.2/.


## Isolated LinkML and SHACL compatibility pilot (PHA-77)

LinkML 1.12.2 and pySHACL 0.40.2 are pinned **only in a separate CI job and virtual environment**, not the normal requirements or runtime. The pilot generates a candidate JSON Schema from a local in-memory LinkML model and records a canonical-versus-candidate acceptance matrix (including nullability, required arrays, duplicate/empty aliases, unknown fields, version and UID constraints). Deliberately do not repair generated output to hide discrepancies. Passing the pilot does not assert parity. Existing JSON Schema and allocator checks remain authoritative; no second production model is adopted.

SHACL validates a locally generated graph against a bounded set of node shapes: required UID, type, status and derivation; valid identifier syntax, parent target class and cardinality, SKOS notation and scheme. Positive and tampered-graph tests use the current ledger. This is not proof of graph completeness, global uniqueness or lineage consistency; existing inventory and integration tests enforce those separately. No network graph, OWL imports, inference, JavaScript or external business payloads. No public graph or production write.

Run in an isolated venv with the exact versions from the semantic-pilot CI job:

```sh
python -m venv /tmp/oih-semantic-pilot
/tmp/oih-semantic-pilot/bin/python -m pip install -r requirements-dev.txt linkml==1.12.2 pyshacl==0.40.2
/tmp/oih-semantic-pilot/bin/python -m pip check
/tmp/oih-semantic-pilot/bin/python -m unittest -v scripts/test_semantic_pilot.py
```

Direct version pins and pip check verify resolution, not vulnerability-free or licence compatibility of every transitive package. Complete dependency lock/hashes, SBOM, licence and vulnerability review before permanent operational adoption. DCAT awaits a real catalogue metadata consumer and scoped inventory.

## PHA-78 — Review remediation and dependency assurance

PR #48 passed CI and merged, but Codex identified a potential null-parent confound in compatibility probes. The root-nullability case is now separate from an explicitly validated non-null child fixture; each field mutation is isolated. A synthetic candidate that rejects null and omits UID/status constraints must expose both missing constraints. The previous 10/12 comparison is historical, not the corrected result.

The dependency-audit matrix resolves core and semantic environments separately, runs pip check, inventories installed versions and declared license metadata, and audits each actual installed package set via separate PyPA pip-audit 2.10.1 (Apache-2.0). CycloneDX JSON SBOM, advisory report, resolved versions and license metadata are retained as private Actions artifacts (14 days). No business payload, private URLs, credentials, graph export or external writes. Public package names and versions are queried against the advisory service. Findings, skipped packages, scan failures or missing evidence must not be silently ignored. Do not auto-upgrade, suppress advisories, or claim licence clearance based on package metadata alone. A resolved-version snapshot is not a hash-locked reproducible build. Review package-specific license texts, advisory applicability, hashes, transitive pinning and toolchain supply chain before operational adoption. See https://pypi.org/project/pip-audit/2.10.1/ and https://pip.pypa.io/en/stable/reference/inspect-report/.

Initial core scan 51692502172 found advisories in bundled pip 25.0.1 (12 report rows, six distinct PYSEC IDs). CI now upgrades the installer to pip 26.3.1 using its verified PyPI wheel SHA-256 before resolving dependencies, including in the audit-tool environment. Source: https://pypi.org/project/pip/26.3.1/. This remediates the reported versions subject to fresh scans; it is not full transitive hash locking.

Initial semantic audit 51692502172 resolved 96 packages, no skipped packages, and found two distinct Docutils 0.22.4 advisories in addition to the pip findings. Sphinx 9.2.0 supports Docutils 0.23 and requires Python >=3.13. The isolated semantic job and matching audit use Python 3.13, Sphinx 9.2.0 and Docutils 0.23.2 (released 2026-12-17); core stays Python 3.12. Re-resolve and rerun semantic tests and audits before approval; no forced incompatible install. Sources: https://www.sphinx-doc.org/en/master/changes/index.html and https://pypi.org/project/docutils/0.23.2/. Corrected probe run 51692502172 passed three tests, with 11/13 schema cases matching; missing parent and duplicate aliases remain genuine mismatches. Canonical validator remains required.
