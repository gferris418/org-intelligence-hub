# Policy: Master Entity Registry and Party-Role Separation

Rules for canonical identities in `registry/` and for the roles those parties hold over time. Domain-neutral: applies to every operating company, country, sector, and domain.


## 0. Contextual identity architecture (PHA-85, proposed transition)

The permanent object is not its current role, relationship, title, sector, ownership or access rights. Existing OWN-, ENT-BUY-, ENT-SUP-, PER- native identifiers and their OIH UIDs are frozen historical identifiers, not type assertions about current behavior. Resolve existing parties before creating records; never create a supplier copy of an existing buyer or a new person for a job change. If the legacy schema cannot represent a neutral new identity or context, record the gap for migration review instead of inventing a role-specific duplicate. The legacy sections below describe current persisted compatibility structures, not the target conceptual model.

| Layer | Stable object / changing assertion |
|---|---|
| Identity | Organization, person, organizational unit, actual software-agent instance; one stable UID per independently managed object. Organization record does not imply legal personality. |
| Classification | Organization kind, industry, sector, function, skill, role definition; controlled concepts separate from their instances. |
| Structure | Organization owns/contains a unit; post is a position within the unit; ownership, legal control, reporting and membership are different relations. Same name or shared function never proves identical unit. |
| Context | Explicit transaction, tender/lot, contract, project, workflow, organization, unit or activity/run, and owning-company viewpoint where applicable. Context can have multiple participants. |
| Assignment | Independent identified assertion: subject UID + role definition + scope/context UID + counterparty if relevant + valid interval + recorded time + evidence and assertion status. Several concurrent roles are allowed. |
| AI | Model/provider/capability definition, persona/role definition, deployed/configured instance and execution run are separate. A definition is not an acting instance. Record the responsible human or organization and delegation context; no legal authority or permissions inferred. |
| Authority | Business role, ability, actual delegation, and platform access are distinct. Owner approval and native platform permissions stay authoritative. |

For example, the Finance function is a shared concept. Our Finance Department and a supplier's Finance Department are different unit UIDs linked to their respective parent organizations and the same function concept; a CFO post is not its incumbent. A person's employee, shareholder and committee memberships are separate scoped assertions. A company can be buyer on one contract and supplier on another on the same day, or change roles later without changing its identity. A merger or actual split requires evidence and reviewed succession/identity decisions, not automatic equivalence.

### Standards and open-source design references (checked 2026-12-25)

| Reference | Proposed application |
|---|---|
| [OMG Commons Ontology Library 1.3](https://www.omg.org/spec/Commons) | Organizations, PartiesAndSituations, RolesAndCompositions: reusable role/situation patterns. |
| [W3C ORG](https://www.w3.org/TR/vocab-org/) | OrganizationalUnit, membership, role, post; map only supported meanings. |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | Person, Organization, SoftwareAgent; qualified association, role, activity, evidence and responsibility. |
| [OWL-Time](https://www.w3.org/TR/owl-time/) and [SKOS](https://www.w3.org/TR/skos-reference/) | Temporal intervals and reusable role/function concept schemes; no name-based identity inference. |
| [OCDS 1.1.5](https://standard.open-contracting.org/latest/en/guidance/map/organization_reference/) and [OASIS UBL 2.5](https://docs.oasis-open.org/ubl/UBL-2.5.html) | Procurement participants referenced once; contextual buyer, procuring entity, tenderer, supplier and other transaction roles. |
| [ISO/IEC 11179-3:2023](https://www.iso.org/standard/78915.html) (amendment 2026 noted), [11179-6:2023](https://www.iso.org/standard/78916.html) | Metadata registry identification, definitions, registration and stewardship; reference only. |
| [ISO 17442-1:2020](https://www.iso.org/standard/78829.html), [ISO 17442-3:2024](https://www.iso.org/standard/85628.html) | LEI and vLEI when actually assigned and applicable; do not mint or require LEIs for ordinary departments/persons. |
| [ISO/IEC 22989:2022](https://www.iso.org/standard/74296.html) | AI concepts and terminology; not legal personhood or access control. |
| [JSON Schema 2020-12](https://json-schema.org/draft/2020-12), [LinkML](https://linkml.io/linkml/), [RDFLib](https://pypi.org/project/rdflib/), [SHACL](https://www.w3.org/TR/shacl/) / pySHACL | Reuse current JSON Schema and tested semantic pilot; evaluate LinkML 1.12.1 and RDFLib 7.6.0 against existing pins before upgrades. SHACL 1.2 is still draft; stable Recommendation is baseline. |

These are design references, not a clause-level compliance claim or instruction to install an ontology platform. FIBO may be evaluated for financial/legal relationships; ERPNext common-party linking illustrates why external system role-specific masters may need explicit crosswalks instead of replacing their native identifiers. Existing PHA-81 owns edition-specific standards catalogue registration.

### Executable compatibility pilot and migration boundary

`scripts/party_context.py` provides a read-only neutral index of legacy organization/person/component UIDs (not equivalence or factual role inference) and a small JSON Schema-based contextual assignment validator/query for synthetic fixtures. `scripts/test_party_context.py` covers simultaneous/changing commercial roles, two distinct Finance units, employee transfer, software-agent definition/instance separation, accountable party, references, hierarchy cycles, temporal cutoffs and duplicate IDs. Synthetic IDs are test-local, not allocated business objects. Pilot intervals are half-open [valid_from, valid_to), with separate recorded_at filtering; existing legacy end dates must be explicitly translated on migration. It is not a complete bitemporal revision/retraction system or authorization API.

Next increment: design one neutral canonical organization/unit/person/agent identity authority using the existing UID ledger, and scoped role definitions/assignments and typed relationships; review actual duplicate/equivalence candidates, never assume names match. Reuse existing UIDs and legacy alias/locator history; new organizations must receive role-neutral type codes, not new BUY/SUP identities. Keep buyer/supplier/customer/employee lists as derived views, while preserving native ERP/accounting IDs and scoped attributes. Review distinct organizational ownership, containment, reporting and legal authority, and permit independently managed departments even when they do not sign contracts. Explicitly migrate legacy role-coded SQL and relation predicates, opportunity/project participation, sync and retrieval only after isolated fresh/upgrade tests. Implement append-only revision/supersession, effective/recorded time, evidence and scoped counterparty/company context before operational use. No production database change or new runtime from this pilot.

## 1. Canonical identities

| Object | ID format | File |
|---|---|---|
| Own operating company | `OWN-<COUNTRY>-<SLUG>` | `registry/companies.yaml` |
| Buyer | `ENT-BUY-<COUNTRY>-<SLUG>` | `registry/buyers.yaml` |
| Supplier | `ENT-SUP-<COUNTRY>-<SLUG>` | `registry/suppliers.yaml` |
| Product | `PRD-<DOMAIN>-<SLUG>` | `registry/products.yaml` |
| Project | `PRJ-<YEAR>-<SEQ>` | `registry/projects.yaml` |
| Person | `PER-<COUNTRY>-<SLUG>` | `registry/people.yaml` |
| Party role | `ROLE-<YEAR>-<SEQ>` | `registry/party-roles.yaml` |

- IDs are immutable, never reused, and never renamed. Name variants are aliases.
- Every registry object carries Business Ontology metadata: `version`, `steward`, `source_of_record`, `verified_at`.

### Stewardship fields

| Field | Meaning |
|---|---|
| `steward` | Person or role accountable for keeping the record correct. May be null until a steward is assigned. |
| `source_of_record` | System or source from which the record is authoritative (for example the registry file, an official notice, or a contract). May be null until known. |
| `verified_at` | Date (`YYYY-MM-DD`) the record was last checked against its source of record, or null if not yet verified. |

These fields are declared for buyers, suppliers, products, and projects in `schemas/entity.schema.json`. A null value means "not yet recorded"; do not guess a steward or verification date.
- Creating or changing canonical IDs, or merging aliases, needs owner approval (`policies/security-approvals.md`).

## 2. Party-Role Separation

A **party** is a person or an organization with one immutable canonical identity. A **party role** is a time-bounded relationship that a party holds in or towards an organization. Identity and roles are stored separately.

- **Identities:** people live in `registry/people.yaml` (`PER-<COUNTRY>-<SLUG>`); organizations are `OWN-*` and `ENT-*` entries. A person record never carries a fixed role.
- **Roles:** `registry/party-roles.yaml` (`ROLE-<YEAR>-<SEQ>`) links `party_type` (`person` | `organization`) and `party_id` (`PER-*`, `OWN-*`, `ENT-*`) to `target_org_id` (`OWN-*` or `ENT-*`), with `role_type`, `valid_from`, `valid_to`, `is_current`, and `status`.
- **Never duplicate a person:** when a person's role changes, keep the same `PER-*` ID. Do not create a new person record for a new job, title, or organization.
- **Never overwrite role history:** to change a role, close the old `ROLE-*` row (set `valid_to`, `is_current: false`, `status: ended`) and add a new `ROLE-*` row. Past roles stay readable.
- **Concurrent overlapping roles:** one party may hold several roles at the same time, for example `employee` and `shareholder` of the same company, or roles in different organizations.
- **Organization-to-organization roles:** an organization may hold several roles towards another, for example `supplier` and `jv_partner`.
- **Authority and access by active role:** signing authority, decision authority (`authority_limit`), and access rights are read from the party's **active** roles (`status: active`, `valid_to` null or in the future) scoped to the relevant `own_company_id`. An ended, suspended, or planned role grants no authority or access.
- **Conflict-of-interest checks:** before recommending a supplier, partner, evaluator, or approver, check whether the person holds active or recent roles across the counterparties involved (for example a role with our company and a role with a bidding supplier). Flag any overlap to the owner; do not decide it yourself.
- **Personal data:** record only what is needed about a person, tag `confidentiality_tier`, and never store credentials, identity document numbers, or other secrets.

## 3. Resolution

- Resolve names of people and organizations to canonical IDs before recording anything.
- If a person cannot be resolved, mark it `unresolved` and propose a match or a new `PER-*` entry; never create silent duplicates.
- Merge duplicates by marking one identity as superseded and keeping its aliases, then repoint its `ROLE-*` rows.

## 4. Organization structure

Optional fields on own companies (`registry/companies.yaml`), buyers (`registry/buyers.yaml`), and suppliers (`registry/suppliers.yaml`):

| Field | Meaning |
|---|---|
| `org_type` | What kind of organization it is: `corporation`, `government_ministry`, `armed_forces`, `hybrid_soe`, `international_org`, `ngo`, `partnership`, `cooperative`, `educational_institution`, `voluntary_association`, `committee`. |
| `parent_org_id` | Canonical `OWN-*` or `ENT-*` ID of the parent organization, or null. |
| `unit_type` | What the unit is within its tree: `legal_entity`, `ministry`, `directorate`, `department`, `committee`, `branch`, `subsidiary`. |

- Set `org_type` only when the classification is clear from a reliable source. Leave it empty rather than guess.
- **Nested organization trees:** `parent_org_id` links a unit to its parent, for example a directorate to its ministry, a subsidiary to its holding company, or a branch to its head office. The parent may be in a different registry file (an own company can be a subsidiary of another own company; a buyer can sit under another buyer).
- `parent_org_id` must not equal the entry's own `id`, and the chain must not form a cycle. `scripts/validate.py` checks references, self-parents, and cycles. The older buyer field `parent` is a legacy alias of `parent_org_id`; keep both in sync when both are set.
- **Committees as organizations:** a standing or ad hoc committee, such as a tender evaluation committee, can be registered as its own organization (`org_type: committee`, `unit_type: committee`) with `parent_org_id` pointing to the body that formed it (for example the ministry or agency). This lets committee membership, decisions, and recommendations be recorded against a stable ID.
- Resolve a unit to its top-level organization by following `parent_org_id` upward when you need to know which legal entity or ministry is ultimately responsible.

## 5. Matrix and committee roles, formal authority, and informal influence

- **Matrix and committee roles:** one party may hold a functional role and a project or committee role at the same time, for example `department_head` in a directorate and `committee_member` of a tender evaluation committee. Record each as its own `ROLE-*` row with its own `target_org_id`; do not merge them.
- **`influence_type`** (optional on `registry/party-roles.yaml`) describes how a role shapes decisions:

| Value | Meaning |
|---|---|
| `formal_approver` | Holds formal authority to approve or reject. |
| `committee_voter` | Votes as a member of a committee. |
| `technical_recommender` | Gives technical or expert recommendations that others decide on. |
| `informal_influencer` | Shapes opinions or outcomes without formal authority (advisers, trusted experts, relationships). |
| `gatekeeper` | Controls access to information, people, or the decision process. |

- **Formal authority vs informal influence:** decision rights come from formal, active roles (`formal_approver`, `committee_voter`) and their `authority_limit`. Informal influence (`informal_influencer`, `gatekeeper`, `technical_recommender`) explains how decisions are shaped but does not grant authority. Record informal influence only when there is a sourced basis, tag it with the right `confidentiality_tier`, and never treat it as decision authority.
- **Principal-agent alignment:** the principal (the organization or owner on whose behalf a decision is made) and the agent (the person or body acting for it) may have different incentives. When assessing a decision, note whose interests the approvers, voters, recommenders, influencers, and gatekeepers serve, and flag possible misalignment or conflicts of interest (see section 2) to the owner.

## 6. Granularity Standards (Split vs. Merge Rules)

How finely to split records, and how to merge duplicates. Domain-neutral.

- **Products (`PRD-*`):** one `PRD-*` per capability or product family. Record specific models or SKUs as attributes or aliases, unless a model is bid or procured independently; then give it its own `PRD-*` and link it with `broader_term` / `narrower_terms`.
- **Opportunities and multi-lot tenders (`OPP-*`):** one `OPP-*` per tender reference. Record individual lots in the optional `lots` list (`lot_no`, `title`, `product_ids`, `estimated_value`, `currency`; see `templates/opportunity.md`). Split lots into separate `OPP-*` records only when they are scored, bid, or awarded independently.
- **Organizations (`OWN-*` / `ENT-*`):** create a separate child organization unit (`parent_org_id` + `unit_type`) only when that unit independently issues tenders, signs contracts, or holds distinct `party_roles`. Otherwise record it as an alias or attribute of its parent.
- **Intelligence notes:** one note per source document or email. Split only when parts carry different `confidentiality_tier` values or belong to different `own_company_ids`.
- **Merges:** never hard-delete a duplicate. Mark the duplicate as `superseded`, pointing to the surviving canonical ID, and keep its names as aliases.

## 7. Competitors and partnerability

Following the Party-Role model, an organization's role depends on the opportunity: the same `ENT-SUP-*` (or other `ENT-*` / `OWN-*`) record can be a supplier or partner on one opportunity and a competitor on another.

- **No duplicate organization records and no separate competitor ID prefix.** Competitors are referenced by their existing canonical IDs.
- On an opportunity, `competitor_ids` lists canonical organization IDs expected to compete, and the Competitors section (`templates/opportunity.md`; `competitors` JSONB in `opportunities`) records `{org_id, is_incumbent, expected_role, estimated_strength, notes}`.
- Competition between organizations is recorded with the approved relation `competes_with` (`registry/relations.yaml`).
- **Partnerability** is optional metadata on supplier records (`registry/suppliers.yaml`, schema `schemas/entity.schema.json`): `partner_types` (`oem`, `supplier`, `solution_provider`, `contractor`, `distributor`, `system_integrator`, `jv_partner`, `local_agent`) and `partnerability` (`exclusivity_status`, `local_representation`, `compliance_status`, `responsiveness`, `co_bid_history_note`). It describes how an organization can partner with us; it does not fix its role.

## PHA-87 — durable contextual catalogue (first migration increment)

The machine-readable [contextual party catalogue](../catalog/contextual-parties.json) and [schema](../schemas/contextual-parties.schema.json) establish a neutral onboarding surface for future organizations, persons, units, posts, configured agent instances and transaction/activity contexts, separate from shared function definitions and role definitions. Exact active UID/alias references resolve to the existing identity ledger; legacy organization records remain compatibility references, not assertions of legal identity, current role or equivalence. Current scope is private Git-side metadata, not live PostgreSQL. Do not create a duplicate neutral record for an existing party: use its existing UID. New party/unit records need the normal owner review and factual evidence; do not infer a department from its function label.

The first controlled vocabulary contains 10 common functions and 17 contextual roles; no real organization, person, department, agent instance or assignment has been added. New neutral IDs use ORG-, PERSON-, UNIT-, POST-, AGINST-, CTX-; the universal allocator assigns the controlled type, including UNIT, POST, FUNC, CTX, RLD, REV. Software instances use INS; definitions remain AGT. Every identified assignment and revision is individually registered. Role definitions specify permitted subject and context kinds; business relationships never authorize execution or access.

Assignments fix subject, role, context, counterparty and our-company viewpoint; corrections to those identity fields require a new assignment and a retraction of the previous one. Revisions are separately identified, numbered from 1, strictly increasing in recorded time, with effective half-open date intervals [valid_from, valid_to), candidate/confirmed/retracted status and evidence reference. The latest revision known by the query observation timestamp is selected **before** effective-date/status filtering. CI checks prior assignments, role definitions and revisions remain unchanged against the comparison base; new revisions append. Retraction preserves previous knowledge. Structure/classification revision history and duplicate/equivalence review remain further migration scope, not a full temporal graph yet.

```sh
python scripts/party_context.py
python scripts/party_context.py --base-ref origin/main
python -m unittest -v scripts/test_party_context.py
python scripts/validate_ids.py check
```

The query is read-only, not a permission engine. Legacy data is not silently converted, merged or moved. PHA-88 adds isolated PostgreSQL persistence and compatibility; PHA-89 reconciles actual sources, tests migration/recovery, and prepares separate owner-approved production cutover. PHA-57/74/64 integrate the canonical interfaces only after the relevant contract is stable. No new dependency or paid service.
