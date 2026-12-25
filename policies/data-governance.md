# Policy: Data Governance (Comprehensive DAMA-aligned)

Holistic data governance operating model aligned with DAMA-DMBOK and informed by ISO 8000 data-quality principles. Domain-neutral: applies to every operating company, country, sector, and domain. This policy integrates authority, accountability, quality, security, architecture, lineage, and continuous improvement into a single coherent system. It does not replace existing policies; it provides the overarching governance frame that binds them.

Owner: Managing Director. Agents propose improvements and flag issues; the owner retains residual control through approval gates and the Decision Ontology.

## 1. Purpose and principles

Treat all managed data as a strategic asset whose value depends on trustworthiness, usability, and fitness for purpose. Governance is continuous, embedded in operations, and measured.

Core principles:
- **Accountability**: every asset has a named steward and a clear source of record.
- **Transparency**: provenance, lineage, and decision history are explicit and auditable.
- **Quality by design**: dimensions of quality are defined, validated where possible, and improved through feedback loops.
- **Security and privacy by design**: classification, isolation, and approval gates are first-class.
- **Holistic consistency**: Business Ontology, Decision Ontology, operational records, classification, and storage routing are governed together, not in isolation.
- **Continuous improvement**: outcomes, calibration, and quality signals feed the learning loop.

## 2. Scope

- Business Ontology (canonical parties, products, projects, roles, taxonomy, relations)
- Decision Ontology and operational registers (opportunities, projects, forecasts, lessons learned, awards)
- Metadata, identifiers, provenance, and classification
- Storage routing, source-of-truth boundaries, and hybrid architecture
- Quality measurement, issue handling, and remediation

## 3. Governance operating model

| Role | Responsibility | Enforcement |
|------|----------------|-------------|
| Managing Director (Owner) | Final authority on policy, exceptions, canonical changes, and high-stakes decisions | Approval gates, Decision Ontology activation |
| Data Steward (per object) | Accuracy and completeness of assigned objects relative to source of record | `steward` field; review in learning loop |
| AI agents | Draft, classify, score, propose quality issues; never activate decisions or change policy unilaterally | `policies/security-approvals.md`, agent instructions |

No separate data-governance committee is created. Residual control remains with the owner. Stewardship is assigned on existing objects.

## 4. Comprehensive mapping to DAMA knowledge areas

| DAMA area | Holistic implementation | Key artefacts and controls |
|-----------|-------------------------|----------------------------|
| Data Governance | Overarching authority, decision rights, policy change process | This policy, Decision Ontology, security-approvals |
| Reference & Master Data | Immutable canonical identities, Party-Role separation, controlled aliases, no silent duplicates | `registry/`, master-entity-registry policy, validation |
| Data Modelling & Design | Consistent entity models, controlled relations, bitemporal history, faceted classification | Schemas, relations.yaml, neon-schema.sql |
| Data Storage & Operations | Clear source-of-truth per data class; hybrid topology; retention classes | storage-routing.yaml, information-science retention |
| Data Security | Confidentiality tiers, cross-company isolation, RLS, approval gateway, untrusted-content rules | security-approvals.md |
| Data Integration & Interoperability | One-way sync from Git authority; classification crosswalks; pluggable storage routing | storage-routing, classifications/ |
| Document & Content Management | Raw confidential bodies stay in M365; sanitized pointers and summaries in Git; retention and disposition | information-science.md, workspace-layout |
| Metadata | Stewardship metadata, provenance tiers, dimension tags, universal serial UIDs, bitemporal axes | information-science, identifier-governance |
| Data Quality | Defined dimensions, structural validation, issue flagging, outcome-based improvement | Section 5, validate.py, learning-loop |
| Data Warehousing & BI | Telemetry metric tree, commercial performance, forecast calibration | learning-loop, forecasting-and-calibration |

## 5. Data quality framework (ISO 8000-informed)

Quality is multi-dimensional and managed end-to-end. The dimensions below are local operational measures informed by ISO 8000; no clause-by-clause mapping or conformity assessment is asserted.

| Dimension | Definition | Enforcement today | Holistic measurement and remediation |
|-----------|------------|-------------------|--------------------------------------|
| Uniqueness | Single canonical identity; duplicates resolved by supersession | ID uniqueness and format checks | Periodic alias and duplicate review; supersession process |
| Validity | Conformance to schemas, controlled vocabularies, and classification standards | JSON Schema, taxonomy, HS/ISIC checks | `unclassified` + `proposed_tags` queue; owner-approved term promotion |
| Completeness | Required stewardship, dimension, and evidence fields present | Schema required fields | Track and reduce null stewards, unverified records, missing provenance |
| Consistency | Referential integrity, no cycles, coherent role history | Reference and cycle validation | Parent-org and role-history audits; cross-ontology consistency checks |
| Accuracy | Alignment with source of record | Provenance tier + `verified_at` | Re-verification cadence; raise tier when evidence improves |
| Timeliness | Current state reflected; history append-only and bias-free | Status lifecycle, bitemporal rules, review/expiry dates | Learning-loop and calibration reviews; decision expiry monitoring |
| Relevance | Fitness for the dimension slice and use case | Focus lists, dimension tagging | Outcome feedback (win/loss, calibration) drives relevance adjustments |
| Traceability | Origin and transformation history are known | Provenance tier, source_of_record, universal UIDs, Decision Ontology | Governance lineage; technical lineage deferred |

### Local verification workflow (informed by ISO 8000)

Reference metadata reviewed 2026-12-25: [ISO 8000-8:2015](https://www.iso.org/standard/60805.html) covers concepts and measurement, [ISO 8000-61:2016](https://www.iso.org/standard/63086.html) covers data-quality management processes, and [ISO 8000-63:2019](https://www.iso.org/standard/65344.html) covers process measurement. The following eight steps are our own lightweight implementation, not a transcription of normative clauses or a certification claim. Structural validation and factual accuracy are distinct.

1. **Define requirements and scope** — Identify the asset class (registry object, decision, opportunity, forecast) and the dimensions that matter for its use.
2. **Establish measurement criteria** — Use schema constraints, provenance tier, `verified_at`, steward presence, and controlled-vocabulary membership as measurable rules.
3. **Collect and sample** — Full population for structural checks (CI); sampled or targeted review for accuracy against source of record.
4. **Apply verification rules** — Run `scripts/validate.py` and `validate_ids.py`; review provenance tier and source_of_record; check parent and role consistency.
5. **Record findings** — Note defects on the object or as a proposed decision; systemic issues enter the learning loop.
6. **Analyse root causes** — Distinguish input-process gaps, missing stewardship, stale verification, or taxonomy gaps.
7. **Remediate and re-verify** — Correct via supersession or new version (never silent overwrite of history); re-run validation.
8. **Report and monitor** — Structural checks are continuous via CI; outcome-based quality is reviewed in the learning loop once operational data exists.

### Quality issue lifecycle

1. Detection: agent or validation flags an issue (missing steward, unresolved entity, low confidence, stale verification, broken reference).
2. Recording: note on the object or proposed decision; systemic issues enter the learning loop.
3. Remediation: owner-approved correction via supersession, new version, or policy change. Historical facts are never silently overwritten.
4. Closure: verification update or decision outcome recorded.

## 6. Stewardship, lineage, and provenance (integrated)

- Every registry object carries `version`, `steward`, `source_of_record`, `verified_at`.
- Every fact carries source and provenance tier.
- Universal UIDs provide durable cross-system identity without replacing native canonical IDs.
- Bitemporal modelling (valid time vs recorded time) on events and indicators ensures reconstructible history.
- Lineage is explicit: Git is sole authority for policies and registry; Neon for operational/temporal data; M365 for raw confidential bodies. Sync is one-way from the authority.
- Conflict-of-interest and principal-agent checks (master-entity-registry) are part of data-quality assurance for role and decision data.

### Lineage approach

The hub currently implements **governance lineage** (accountability, source of record, provenance tier, bitemporal history, supersession, and source-of-truth boundaries) rather than automated technical column-level or pipeline-execution lineage.

| Layer | Current practice | Future option (owner-approved only) |
|-------|------------------|-------------------------------------|
| Governance lineage | Source-of-truth map, provenance tiers, bitemporal events, Decision Ontology supersession, universal UIDs | Strengthen documentation and validation of these links |
| Technical / column lineage | Not implemented | OpenLineage events + lightweight backend (Marquez) or catalog (OpenMetadata) if pipelines grow; SQL parsers for Neon queries |
| Impact analysis | Manual via Git history, schemas, and owner review | Add only when change volume justifies the operational cost |

No external lineage platform is adopted by default. Any introduction of OpenLineage, Marquez, OpenMetadata, DataHub, or similar requires an owner-approved decision, impact analysis, and compatibility with the existing Git source-of-truth and free-tier constraints. See `knowledge/patterns/data-lineage-evaluation.md` for a lightweight comparison.

## 7. Architecture and security integration

Governance is enforced through the hybrid architecture:
- Source-of-truth boundaries prevent dual-write ambiguity.
- Confidentiality tiers and cross-company isolation are applied uniformly.
- Approval gateway (when active) binds high-stakes actions to exact digests and owner approval.
- Untrusted-content checklist treats ingested material as data, not instructions.

## 8. Measurement, compliance, and continuous improvement

- Structural compliance: `scripts/validate.py` + CircleCI on every change.
- Policy compliance: agent instructions + owner review of approval packets and decisions.
- Outcome measurement: scoring vs results, forecast calibration (Brier, MAE, factor attribution), commercial performance metric tree.
- Improvement: quarterly (and ad-hoc) learning loop proposes single-loop (weight/threshold) or double-loop (criteria/model) changes; all changes are owner-approved PRs logged as decisions.
- Future telemetry may include quality counters (null stewards, unresolved entities, classification confidence distribution).

## 9. Exceptions and change control

- Exceptions require `decision_type: exception` with reason, evidence, and expiry.
- Policy or taxonomy changes require owner-approved pull request and `DEC-*` record with `decision_type: policy_change`.
- No automatic re-keying or mass changes; additive approaches preferred (see identifier governance).

## 10. Related policies and artefacts

This policy is the integrating frame. Detailed rules remain in:
- `policies/master-entity-registry.md` (identities, Party-Role, organisation structure)
- `policies/information-science.md` (classification, provenance, retention, metadata)
- `policies/identifier-governance.md` (universal identifiers)
- `policies/security-approvals.md` (residual control, approvals, isolation)
- `policies/learning-loop.md` and `policies/forecasting-and-calibration.md` (improvement and measurement)
- `catalog/storage-routing.yaml` (architecture and authority boundaries)
- `scripts/validate.py` and related validators (structural enforcement)
- `knowledge/patterns/data-lineage-evaluation.md` (lightweight tool comparison)

Agents must apply this policy together with the referenced policies rather than in isolation.
