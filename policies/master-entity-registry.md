# Policy: Master Entity Registry and Party-Role Separation

Rules for canonical identities in `registry/` and for the roles those parties hold over time. Domain-neutral: applies to every operating company, country, sector, and domain.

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
