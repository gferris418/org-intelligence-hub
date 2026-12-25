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

## Corporate, business, enterprise and sector standards reference matrix (PHA-79)

**Status: proposed reference inventory; not adopted controls, certification, or legal advice.** Owner requested expansion on 2026-12-25. Extend this existing PHA-75 adoption register rather than creating a competing source of truth. This slice is a reference matrix, not a new logical registry: the machine-readable classification records in [international classifications](../catalog/classifications/standards-registry.yaml) and their existing universal IDs remain authoritative. Each approved additional standard/edition must subsequently receive an immutable STD UID through the existing reviewed allocator, not a manually invented serial. A standard is recorded once; applicability is many-to-many. Reference identifiers below are issuer identifiers, not new hub UIDs.

### Classification and applicability model

| Facet | Meaning / authority |
|---|---|
| Company and country | Existing own_company_id and country_code; determine legal jurisdiction and entity scope separately. |
| Sector | Existing canonical buyer/market segment slug; do not equate to industry. |
| Industry | Existing canonical industry slug, crosswalk to versioned ISIC; preserve national/regional mappings. |
| Domain | Existing canonical subject-area slug. |
| Department/function | Proposed operational function labels below; not approved taxonomy slugs or a claim that departments exist. APQC PCF is a candidate process crosswalk. |
| Category | Proposed control family (governance, finance, quality, information, operations, people, sustainability, technical, etc.). |
| Classification | Explicit scheme, edition, external code and mapping relationship; exact, broader, narrower, related or unmapped only when evidenced. |
| Applicability | Company, jurisdiction, activity, contract, product/service, asset, role, lifecycle, requirement and effective date; not inferred merely from a sector label. |
| Authority/type | Law/regulation or convention; contractual requirement; formal standard; guidance/framework; open specification; classification; open-source implementation. Record separately. |

Use existing controlled sector/domain/industry slugs when assigning actual records. All broader business and industry labels below are search/display facets only; use unclassified and proposed_tags where appropriate until owner-approved taxonomy expansion. Empty/unmapped is preferable to a fabricated mapping. Sector and industry profiles are optional overlays on the common enterprise baseline, not duplicated standards. Applicability decisions require an owner, evidence, effective date and scope; local law, applicable contract and buyer requirements must be checked before treating voluntary guidance as mandatory.

### A. Cross-industry corporate and functional reference candidates

P0 = foundational gap assessment; P1 = evaluate against a real workflow; P2 = conditional on an actual sector/contract or control need. All entries remain candidates unless existing documented implementation evidence establishes otherwise. Issuer links are discovery anchors, not a claim every edition has been individually verified.

| Department / domain | Category | Standard, framework or guideline (issuer) | Why / intended evidence | Priority |
|---|---|---|---|---|
| Board / executive | Governance | [G20/OECD Principles of Corporate Governance](https://www.oecd.org/en/publications/g20-oecd-principles-of-corporate-governance-2023_ed750b30-en.html) (2023); ISO 37000 | Decision authority, accountability and stakeholder oversight; decision register | P0 |
| Strategy / executive | Performance and processes | [APQC PCF](https://www.apqc.org/process-frameworks); Balanced Scorecard; OKRs | Map functions and processes; KPI definitions, targets and decision evidence; distinguish methods from standards | P1 |
| Risk / compliance | Enterprise risk | ISO 31000; [COSO ERM and internal control](https://www.coso.org/) | Risk register, control ownership, assessments and residual risk | P0 |
| Legal / ethics | Compliance | ISO 37301; ISO 37001; [OECD responsible business conduct](https://mneguidelines.oecd.org/) | Obligations, anti-bribery controls, due diligence and exceptions | P0 |
| Internal audit | Assurance | [IIA Global Internal Audit Standards](https://www.theiia.org/en/standards/); ISO 19011 | Audit scope, findings, remediation and independence as applicable | P1 |
| Finance / accounting | Financial reporting | [IFRS Accounting Standards and IFRS for SMEs](https://www.ifrs.org/issued-standards/); applicable local GAAP | Entity-specific reporting basis, accounting policy, evidence and reconciliations | P1 |
| Treasury / banking | Payments and guarantees | [ISO 20022](https://www.iso20022.org/); [ICC UCP 600, URDG 758, ISP98](https://iccwbo.org/) | Message contracts, documentary credit/guarantee terms and transaction review | P1 |
| Tax / finance | Jurisdictional compliance | [OECD transfer pricing guidelines](https://www.oecd.org/en/topics/transfer-pricing.html); national tax rules | Obligation register, documentation and local professional review | P2 |
| Customer / sales / marketing | Quality and service | ISO 10001, 10002, 10004; ISO 20252; [ICC Advertising and Marketing Communications Code](https://iccwbo.org/) | Service commitments, complaints, satisfaction and responsible market research | P1 |
| Procurement / tender | Procurement governance | ISO 20400; [OCDS](https://standard.open-contracting.org/); [OASIS UBL](https://www.oasis-open.org/standard/ubl/) | Supplier due diligence, tender lifecycle, award and business-document interoperability | P0 |
| Supplier / partner | Relationship and ownership | ISO 44001; [GLEIF LEI](https://www.gleif.org/); [BODS](https://standard.openownership.org/) | One legal entity identity, role evidence and ownership statements; verify disclosure/privacy constraints | P0 |
| Supply chain / logistics | Delivery and traceability | [ASCM SCOR DS](https://www.ascm.org/corporate-solutions/standards-tools/scor-ds/); ISO 28000; [GS1 GTIN/GLN/SSCC/EPCIS](https://www.gs1.org/standards); [UN/CEFACT](https://unece.org/trade/uncefact); ICC Incoterms 2020 | Supply chain performance, trade documents and shipment traceability | P1 |
| Operations / quality | Integrated management | ISO 9001; ISO 10005; ISO 10006; ISO 19011 | Process quality plans, acceptance criteria, nonconformities and corrective actions | P0 |
| HR / administration | People and competence | ISO 30414, 30405, 10015; [ILO international labour standards](https://www.ilo.org/international-labour-standards) | Workforce metrics, recruitment, skills and training evidence; privacy and employment law review | P1 |
| Occupational health / safety | HSE | ISO 45001; ISO 45003 | Hazard register, incident reporting and worker wellbeing controls where applicable | P1 |
| Sustainability / ESG | Environment and disclosure | ISO 14001, 14064-1, 50001, 26000; [GHG Protocol](https://ghgprotocol.org/); [GRI](https://www.globalreporting.org/standards/); IFRS S1/S2 | Materiality, environmental metrics and assurance; distinguish impact from investor-focused disclosures | P1 |
| Business continuity / facilities | Resilience and assets | ISO 22301, 41001, 55001 | Recovery plans, asset inventories, continuity tests and maintenance | P1 |
| PMO / project delivery | Project management | ISO 21502, 21503, 21504; [PMI standards](https://www.pmi.org/standards); [BPMN and DMN](https://www.omg.org/) | Scope, milestones, dependencies, change control, acceptance and decision rules | P1 |
| R&D / engineering | Innovation and design | ISO 56002; ISO/IEC/IEEE 15288 and 42010; [C4](https://c4model.com/) | Architecture decisions, lifecycle evidence, requirements and verification | P1 |
| Enterprise architecture / IT | Capability and service management | [TOGAF and ArchiMate](https://www.opengroup.org/); ISO/IEC 20000-1; [COBIT](https://www.isaca.org/resources/cobit); ITIL | Capability map, service ownership, change and incident records; avoid heavyweight duplication | P1 |
| Information security / privacy | Security controls | ISO/IEC 27001, 27002, 27701; [NIST CSF](https://www.nist.gov/cyberframework); [CIS Controls](https://www.cisecurity.org/controls); [OWASP](https://owasp.org/) | Data handling, access, threat assessment, incidents and control evidence | P0 |
| Records / knowledge | Metadata and retention | ISO 15489, 23081, 30301, 30401; ISO 19005 (PDF/A); [Dublin Core](https://www.dublincore.org/); [RO-Crate](https://www.researchobject.org/ro-crate/) | Provenance, retention, document metadata and evidence packages | P0 |
| Data governance / analytics | Master data and lineage | ISO 8000, ISO/IEC 11179, 25012; [FAIR](https://www.go-fair.org/fair-principles/); [OpenLineage](https://openlineage.io/); [JSON Schema](https://json-schema.org/); W3C RDF/JSON-LD/SKOS/PROV-O/SHACL/DCAT | Retain canonical schemas; check data quality, taxonomy, lineage and interoperable export | P0 |
| AI / automation | AI governance | ISO/IEC 42001, 23894, 22989; [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework); [OWASP GenAI](https://genai.owasp.org/) | Model/tool registry, evaluation, risk, authorization and human review | P0 |
| Integration / software | API and agent portability | [OpenAPI](https://spec.openapis.org/oas/); [AsyncAPI](https://www.asyncapi.com/); [MCP](https://modelcontextprotocol.io/); [A2A](https://a2a-protocol.org/); [Agent Skills](https://agentskills.io/); [AGENTS.md](https://agents.md/) | Typed interfaces, portability, versioned skill contracts and negative tests | P0 |
| DevSecOps | Supply chain and delivery | [NIST SSDF](https://csrc.nist.gov/projects/ssdf); [OpenSSF Scorecard](https://scorecard.dev/); [SLSA](https://slsa.dev/); [SPDX](https://spdx.dev/); [CycloneDX](https://cyclonedx.org/); [Sigstore](https://www.sigstore.dev/); [REUSE](https://reuse.software/) | CI checks, SBOM, provenance, dependency licensing and release gates; no duplicate scanning stack without need | P0 |
| Digital experience | Accessibility and content | [WCAG](https://www.w3.org/WAI/standards-guidelines/wcag/); [CommonMark](https://commonmark.org/) | Accessible dashboards and portable human-readable documentation | P1 |

ISO/IEC references are family/number-level candidates; use the [ISO catalogue](https://www.iso.org/standards.html), [ISO management systems list](https://www.iso.org/management-system-standards.html) and [IEC catalogue](https://webstore.iec.ch/) for exact editions, amendments, applicability and terms. ISO public catalogue descriptions are not a license to copy full normative clauses. The single-owner operating model is unchanged: functions describe accountabilities, not new roles, hiring, permissions or mandatory committees.

### B. Sector and industry overlays (candidate profiles)

These are broad economic-activity coverage groups, not new canonical tags. Use exact ISIC edition/codes after verifying the actual organization activity; distinguish producer, trader, buyer, operator and regulator. Every overlay inherits relevant cross-industry references above.

| Sector / industry coverage | Domain / candidate references | Applicability and evidence |
|---|---|---|
| Agriculture, forestry, fisheries | ISO 22000; [Codex Alimentarius](https://www.fao.org/fao-who-codexalimentarius/); [FSC](https://fsc.org/); [MSC](https://www.msc.org/) | Food safety, sustainable sourcing and chain of custody; product/activity and scheme-specific |
| Mining / extractives | [EITI](https://eiti.org/); [ICMM](https://www.icmm.com/); ISO 14001/45001 | Transparency, environmental and occupational risk; applicable site/jurisdiction |
| Manufacturing / industrial equipment | ISO 9001, ISO 10303 STEP; IEC 61508, IEC 62443; [IEC](https://www.iec.ch/) | Product data, quality, functional safety and OT security; product/system scope |
| Electricity, gas, energy | ISO 50001; IEC 61850, IEC 62443; [IEC](https://www.iec.ch/) | Energy metrics, utility interoperability and OT assurance |
| Water, sanitation, waste | ISO 24510/24511/24512, 14001; [WHO](https://www.who.int/) guidance | Service quality, water safety and environmental obligations |
| Construction / infrastructure / real estate | ISO 19650, ISO 16739 IFC; [buildingSMART](https://www.buildingsmart.org/); [OC4IDS](https://standard.open-contracting.org/infrastructure/) | BIM exchange, project delivery and infrastructure disclosure |
| Wholesale, retail, trading, e-commerce | GS1; UBL; UN/CEFACT; ICC Incoterms; [PCI SSC](https://www.pcisecuritystandards.org/) PCI DSS when in scope | Product, order and payment interoperability |
| Maritime / shipping / ports / shipbuilding | [IMO conventions and codes](https://www.imo.org/); [IALA S1040 VTS](https://www.iala.int/product/s1040/); [IHO](https://iho.int/) S-100; [IACS](https://iacs.org.uk/) unified requirements | Safety and navigation documentation, class/flag/port scope, contractual acceptance; SOLAS/MARPOL/ISM/ISPS only as applicable |
| Aviation / aerospace / rail / road | [ICAO](https://www.icao.int/); [IAQG](https://iaqg.org/) 9100 series; ISO 22163; ISO 39001 | Mode-specific quality, safety, transport regulations and acceptance |
| Warehousing / logistics | GS1 EPCIS; ISO 28000; UN/LOCODE; SCOR DS | Location, custody, shipment and service records |
| Accommodation / food service | ISO 22000; Codex HACCP; ISO 21401 | Food safety and accommodation sustainability |
| Information / communication / software | ISO/IEC 27001, 20000-1, 25010; W3C; [IETF](https://www.ietf.org/); [ITU](https://www.itu.int/); IEEE 802 | Security, interoperability, quality and communications contracts |
| Finance / insurance | IFRS; ISO 20022; [FATF](https://www.fatf-gafi.org/); [BCBS](https://www.bis.org/bcbs/); [IAIS](https://www.iaisweb.org/) | Regulated entity obligations, AML/KYC, supervisory and reporting scope; no compliance inference from data |
| Professional / scientific / technical services | ISO/IEC 17025, 17020; ISO 9001; [OECD GLP](https://www.oecd.org/) | Laboratory/inspection scope, quality records and accreditation where needed |
| Administrative / support services | ISO 41001, 9001, 18788 as applicable | Facility/service quality and responsible security operations |
| Public administration / government procurement | OCDS; [UNCITRAL procurement model law](https://uncitral.un.org/en/texts/procurement); [PEFA](https://www.pefa.org/) | Procurement transparency, procedure evidence and jurisdictional rules |
| Defense / security procurement | ISO 9001; applicable [NATO AQAP](https://www.nato.int/) quality assurance references; applicable buyer terms and national export-control law | Contract-specific quality, documentation, controlled-information review and lawful eligibility only; no operational weapon guidance |
| Education | ISO 21001; [1EdTech](https://www.1edtech.org/) | Educational organization quality and learning-system interoperability |
| Healthcare / medical devices / life sciences | ISO 13485, 14971, 15189; [HL7 FHIR](https://hl7.org/fhir/); [DICOM](https://www.dicomstandard.org/); IEC 62304 | Device/lab quality, health data privacy and clinical interoperability; product regulatory scope |
| Arts / entertainment / recreation | ISO 20121; W3C WCAG; [IPTC](https://iptc.org/) metadata | Event sustainability, accessibility and rights metadata |
| Other services / household / extraterritorial activities | ISO 9001 where appropriate; national law and organization-specific obligations | Record justified non-applicability; no automatic blanket adoption |

### C. Classification and external identifiers

Reuse existing ISIC Rev. 4, HS 2022, CPC 2.1, NAICS, NACE, UNSPSC, CPV, GICS, ICB, NSN, ECCN and ISO reference records from the international classification registry rather than duplicating them. Evaluate newer ISIC Rev. 5 and CPC 3.0 from [UNSD ISIC](https://unstats.un.org/unsd/econstats/classifications/isic) and [UNSD CPC](https://unstats.un.org/unsd/classifications/Econ/CPC.cshtml) as parallel versioned crosswalks; no silent replacement of existing codes, Neon rows or taxonomy. Also evaluate COFOG (government functions), ISCO (occupations), ISCED (education), APQC PCF (processes), ICS (standards subjects), GS1 identifiers (products/locations), ISO 17442 LEI (legal entities), IETF RFC 9562 UUID (optional machine aliases), ISO 639 / BCP 47 (languages) and UN/LOCODE (trade locations). Preserve scheme-specific semantics, editions, official source, code, mapping confidence and redistribution rights. Codes and classification do not identify the hub entity or imply permission, certification or equivalence.

### D. Open-source implementation shortlist (no new dependency authorized)

| Domain | Candidates / official project | Evaluation boundary |
|---|---|---|
| Semantic data | [RDFLib](https://github.com/RDFLib/rdflib), [pySHACL](https://github.com/RDFLib/pySHACL), [LinkML](https://linkml.io/) | Reuse existing PHA-75/77/78 pilots; no duplicate validator or second authority |
| Security / policy | [OPA](https://www.openpolicyagent.org/), [Gitleaks](https://github.com/gitleaks/gitleaks), [Trivy](https://github.com/aquasecurity/trivy), [OSV-Scanner](https://github.com/google/osv-scanner), [Syft](https://github.com/anchore/syft), [Cosign](https://github.com/sigstore/cosign) | Compare existing CI/audit coverage; isolated fixture, least privilege, versions and transitive risk |
| Business applications | [ERPNext](https://github.com/frappe/erpnext), [Odoo Community](https://github.com/odoo/odoo), [OpenProject](https://www.openproject.org/) | Reference patterns only; no ERP installation, source-of-truth migration or duplicate project system |
| Workflow / reporting | [Mermaid](https://mermaid.js.org/), [Apache Superset](https://superset.apache.org/), [Metabase](https://github.com/metabase/metabase) | Use existing stack first; evaluate only for actual process/report consumers |
| Observability / interoperability | [OpenTelemetry](https://opentelemetry.io/), [Apache Arrow](https://arrow.apache.org/), [Apache Parquet](https://parquet.apache.org/) | Demonstrated runtime or data-exchange need; no new service by default |
| Accessibility | [axe-core](https://github.com/dequelabs/axe-core) | Add only against a real web interface; supplement with manual checks |

Open specification, free-to-read reference, open-source software and redistributable dataset are distinct. Check each license/edition, upstream maintenance, security posture, deployment cost, compatibility, privacy and existing tool overlap before proposing installation. No paid standards procurement or platform upgrades in this slice.

### E. Adoption and verification backlog

1. P0: Reconcile references with existing PHA-75 and classification records; identify actual implementation evidence (implemented, partial, gap, unknown, not applicable). Verify issuer, exact edition, effective/supersession dates, license/redistribution and source URL for each candidate selected for adoption. Do not equate a reference list with a compliance audit.
2. P0: Propose one versioned machine-readable standards catalogue and applicability records reusing existing ID ledger STD allocations and classification aliases; no duplicate native IDs or new authority. Each approved record has issuer/reference/edition, type, lifecycle, why, scope, source, steward, reviewed date, controls, evidence links and review/exception fields. Multiple applicability rows reference one standard. Use existing JSON Schema and allocator, then test uniqueness, references, malformed input, unknown facets and backward compatibility. Resolve via existing identifier workflow; review base lineage before merge.
3. P1: Select one real owner-authorized company/tender or supplier verification workflow. Map corporate, procurement, quality, evidence and AI controls to actual requirements and acceptance tests, with explicit jurisdiction/contract applicability; no external outreach, certification, tender submission or database write authorized.
4. P1/P2: Evaluate process and sector profiles only when triggered by real work; reuse common controls, document coverage gaps and exceptions, preserve native platform permissions. Review standards changes periodically or when requirements change; no automated upgrades or active-policy changes without owner approval.

Acceptance: reviewed issuer metadata and applicable scope; deduplicated, stable IDs and classification crosswalks; no contradictory authority, false compliance statements or copied restricted texts; focused negative tests and green repository CI before machine-readable adoption. PHA-79 tracks this expansion; PHA-75 remains the semantic adoption workstream and PHA-78 remains the dependency assurance workstream. No production deployment or external sharing.

## PHA-80 — initial machine-readable catalogue

The [enterprise standards catalogue](../catalog/enterprise-standards.json) holds 12 edition-specific reference proposals and seven screening profiles. Existing classification IDs remain authoritative in the international classification registry; profiles reference those IDs rather than duplicating records. Department/category values are controlled profile facets, not additions to the canonical business taxonomy. Empty scope lists mean unspecified, never universally applicable. Publication metadata is checked against issuer pages; reference-only means no reproduction permission or licence clearance is asserted. ISO 9001:2026 is a distinct edition (published 16 September 2026); check transitional contractual requirements. No profile is an applicability determination or a compliance assertion. Candidate rights, effective dates, amendments, local obligations, controls, evidence, lifecycle transitions and actual business workflow verification remain follow-on work.

The catalogue and profiles use the existing STD/FRM discovery rule mechanism. Proposed serial allocations follow the existing deterministic ordering, parent and mnemonic conventions; existing rows are unchanged. Validate with the canonical identifier checker and review against the current base before merge. Run:

```sh
python scripts/validate_standards.py
python -m unittest -v scripts/test_standards.py
python scripts/validate_ids.py check
````
