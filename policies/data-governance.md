# Policy: Data Governance (DAMA-aligned)

Lightweight data governance operating model aligned with DAMA-DMBOK principles. Domain-neutral: applies to every operating company, country, sector, and domain. This policy does not replace existing policies; it makes their governance intent explicit and adds measurable data-quality expectations.

Owner: Managing Director. Agents propose; the owner approves policy changes and exceptions via pull request and Decision Ontology records.

## 1. Purpose and scope

Treat data as a managed asset. Establish clear authority, accountability, quality expectations, and improvement loops for the Business Ontology, Decision Ontology, operational registers, and related metadata.

Scope covers:
- Canonical registry objects (`registry/`)
- Decision, opportunity, project, forecast, and lessons-learned records (`registers/`)
- Classification and taxonomy
- Metadata, provenance, and identifiers
- Storage routing and source-of-truth boundaries

## 2. Governance operating model (single-owner residual control)

| Role | Responsibility |
|------|----------------|
| Managing Director (Owner) | Final authority on policy, exceptions, canonical ID changes, and high-stakes decisions |
| Data Steward (assigned per object) | Keeps a registry or register object accurate; recorded in the `steward` field |
| AI agents | Draft, classify, score, propose; never finalise active decisions or change policies without approval |

Decision rights follow `policies/security-approvals.md` and the Decision Ontology. No new multi-user roles are created; stewardship is assigned on existing objects.

## 3. Mapping to DAMA knowledge areas

| DAMA area | How it is implemented here | Primary location |
|-----------|----------------------------|------------------|
| Data Governance | This policy + single-owner model + Decision Ontology | `policies/data-governance.md`, `policies/security-approvals.md` |
| Reference & Master Data | Immutable canonical IDs, Party-Role separation, aliases | `registry/`, `policies/master-entity-registry.md` |
| Data Modelling & Design | Entity schemas, relations, bitemporal events | `schemas/`, `db/neon-schema.sql` |
| Data Security | Confidentiality tiers, RLS, cross-company isolation, approval gates | `policies/security-approvals.md` |
| Metadata | Stewardship fields, provenance tiers, dimension tags, universal UIDs | `policies/information-science.md`, `policies/identifier-governance.md` |
| Data Quality | Structural validation + data-quality dimensions (section 4) | `scripts/validate.py`, this policy |
| Data Architecture | Hybrid Git + Neon + M365 with clear source-of-truth | `catalog/storage-routing.yaml` |
| Document & Content Management | Retention classes, M365 as source of truth for raw confidential bodies | `policies/information-science.md` |
| Data Integration | One-way Git → Neon, classification crosswalks | `catalog/storage-routing.yaml`, `catalog/classifications/` |

## 4. Data quality dimensions

Every managed object is expected to meet these dimensions. Current enforcement is primarily structural (schemas + CI). Measurement and improvement are added below.

| Dimension | Definition | Current enforcement | Measurement / improvement |
|-----------|------------|---------------------|---------------------------|
| Uniqueness | One canonical identity; no silent duplicates | ID format + uniqueness checks in `scripts/validate.py` | Alias review; mark superseded rather than delete |
| Validity | Values conform to controlled vocabularies and schemas | JSON Schema + taxonomy checks | Flag `unclassified` and `proposed_tags` for owner review |
| Completeness | Required stewardship and dimension fields present | Schema required fields | Track null `steward`, `source_of_record`, `verified_at` |
| Consistency | Cross-references resolve; no broken parents or cycles | Reference and cycle checks | Parent-org and role-history audits |
| Accuracy | Facts match their source of record | Provenance tier + `verified_at` | Raise tier or re-verify on review |
| Timeliness | Records reflect current state; history is append-only | Bitemporal rules; status lifecycle | Review date / expiry on decisions; learning loop |

### Data quality issue handling

- Agents flag quality issues (missing steward, unresolved entity, low-confidence classification, stale verification) in the relevant record notes or as a proposed decision.
- Recurring or systemic issues are raised in the quarterly learning loop (`policies/learning-loop.md`).
- No silent correction of historical facts; use supersession or new version.

## 5. Stewardship and accountability

- Every registry object must carry `version`, `steward`, `source_of_record`, and `verified_at` (null allowed until assigned).
- The steward is accountable for correctness within the recorded source of record.
- Changes to canonical IDs, taxonomy, or relation predicates require owner approval.
- Decisions bind an owner and authority limit once active.

## 6. Lineage and provenance

- Every fact records source and provenance tier (`verified`, `reported`, `inferred`).
- Universal identifiers (`OIH-…`) provide a durable joining key across files and logical objects.
- Bitemporal history (valid time vs recorded time) prevents hindsight bias.
- Raw confidential bodies remain in their source system (M365); only sanitized pointers and summaries enter Git.

## 7. Compliance and measurement

- Structural compliance is enforced by `scripts/validate.py` and CircleCI on every PR.
- Policy compliance (approvals, conflict-of-interest surfacing, confidentiality) is agent instruction + owner review.
- Outcome feedback (scoring vs results, forecast calibration, learning loop) provides the improvement mechanism.
- Telemetry may later record simple data-quality counts (e.g., objects with null steward, unresolved entities).

## 8. Exceptions and changes

- Exceptions require an explicit decision (`decision_type: exception`) with reason and expiry.
- Policy changes ship as owner-approved pull requests and are logged as `DEC-*` records with `decision_type: policy_change`.
- This policy may be refined as operational data accumulates; it does not require a separate data-governance committee.

## 9. Related policies

- `policies/master-entity-registry.md` — canonical identities and Party-Role
- `policies/information-science.md` — classification, provenance, retention
- `policies/identifier-governance.md` — universal identifiers
- `policies/security-approvals.md` — approval gates and residual control
- `policies/learning-loop.md` — continuous improvement
- `policies/forecasting-and-calibration.md` — outcome measurement
