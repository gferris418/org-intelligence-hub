# Policy: Information Science

How every email, tender, product note, web update, and document is classified, identified, and stored. This policy is domain-neutral: it applies to every operating company, country, sector, domain, and industry.

## 1. Classification dimensions

Classify every normalized item by these first-class tags:

| Dimension | Meaning | Value format |
|---|---|---|
| `own_company_id` | Our operating company the item relates to (`registry/companies.yaml`) | `OWN-<COUNTRY>-<SLUG>`, or a list when it relates to several |
| `country_code` | Country the item concerns | ISO 3166-1 alpha-2 |
| `domain` | Broad subject area | Short label defined in the relevant domain pack |
| `industry` | Commercial industry | Short label |
| `sector` | Buyer or market segment | Short label |
| Format | Source type | email, tender_notice, tender_document, article, brochure, meeting_note, contract, other |

Also link canonical entity IDs: own companies (`OWN-*`), buyers (`ENT-BUY-*`), suppliers (`ENT-SUP-*`), products (`PRD-*`), opportunities (`OPP-*`), projects (`PRJ-*`).

If a dimension is unknown, record it as `unknown` rather than guessing. Domain packs (`knowledge/domains/`) may define the allowed labels for their scope.

## 2. Canonical IDs and aliases

- One immutable canonical ID per object.
- Variations (spellings, abbreviations, local-language names, brand names) are aliases in `registry/`.
- Resolve names to IDs before storing. If unresolved, mark as `unresolved` and propose a match or new entry; never create silent duplicates.
- IDs are never reused or renamed. Merge duplicates by recording one as superseded, keeping its aliases.

## 2a. Party-Role separation in the entity model

**PHA-85 transition:** the role-neutral contextual architecture in `policies/master-entity-registry.md` section 0 governs new design; the following paragraphs describe existing compatibility structures. Identity, role definition, contextual assignment, unit, function, position, agent definition/instance/run and platform permissions must not be conflated.

The Business Ontology separates immutable canonical identity from time-bounded roles:

- People are canonical identities (`PER-<COUNTRY>-<SLUG>`, `registry/people.yaml`); organizations are `OWN-*` and `ENT-*`.
- Roles are separate, time-bounded assignments (`ROLE-<YEAR>-<SEQ>`, `registry/party-roles.yaml`) that may overlap and change over time.
- Role changes never duplicate a person and never overwrite role history.

See `policies/master-entity-registry.md`, section 2.

## 2b. Organization structure and influence

- Organizations (own companies, buyers, suppliers) may carry `org_type` (corporation, government ministry, armed forces, hybrid state-owned enterprise, international organization, NGO, partnership, cooperative, educational institution, voluntary association, committee).
- Organizations form nested trees through `parent_org_id` (parent `OWN-*` or `ENT-*` ID; never itself; no cycles) and `unit_type` (legal entity, ministry, directorate, department, committee, branch, subsidiary). Committees such as tender evaluation committees can be modeled as units of the body that formed them.
- Party roles may carry `influence_type` (formal approver, committee voter, technical recommender, informal influencer, gatekeeper) to separate formal authority from informal influence. Matrix and committee roles are separate `ROLE-*` rows held concurrently.
- Principal-agent alignment: check whose interests each actor in a decision serves.

See `policies/master-entity-registry.md`, sections 4 and 5.

## 3. Business Ontology object metadata

Every registry object carries:
- `version` — version of the object's definition; increment when the definition changes.
- `steward` — the person or role accountable for the object being correct.
- `source_of_record` — the system or document that is authoritative for the object.
- `verified_at` — date the object was last verified, or null.

## 4. Storage format

- Human-readable Markdown with YAML frontmatter for every intelligence note (`templates/intelligence-note.md`).
- Structured records in Neon (`db/neon-schema.sql`) for querying, scoring, and telemetry.
- Raw source files (PDFs, emails, brochures, contracts) stay where they live (e.g., M365 SharePoint/Outlook); notes link back to them. See `catalog/storage-routing.yaml`.

## 5. Provenance

Every stored fact records:
- `source`: URL, email message ID, or document reference.
- `captured_at`: when it was learned.
- `effective_date`: when it was/is true, if known.
- `provenance_tier`: `verified`, `reported`, or `inferred`.

Rules:
- Prefer original/official sources.
- Keep conflicting sources and flag the conflict.
- `inferred` content must be labeled as analysis.

## 6. Taxonomy maintenance

- Tag new items against `registry/products.yaml`, `registry/buyers.yaml`, and the relevant domain pack.
- Periodically review `unclassified` items and propose new taxonomy branches or domain packs to the owner; do not add branches without confirmation.

## 7. Versioning

- Do not overwrite historical facts (leadership, budgets, prices). Add a new version with its dates.
- Git history is the audit trail for Markdown; Neon tables keep `captured_at` for records.

## 8. Faceted classification

Items are classified along **orthogonal facets**: each facet is independent, and an item can carry a value on every facet. This keeps classification multi-dimensional across companies, countries, sectors, and domains.

| Facet | Meaning | Values / format | Field |
|---|---|---|---|
| Own company | Which of our operating companies the item relates to | `OWN-<COUNTRY>-<SLUG>` (list when several) | `own_company_id` / `own_company_ids` |
| Country | Country the item concerns | ISO 3166-1 alpha-2 | `country_code` |
| Sector | Buyer or market segment | Canonical slug from `registry/taxonomy.yaml` | `sector` |
| Domain | Broad subject area | Canonical slug from `registry/taxonomy.yaml` | `domain` |
| Industry | Commercial industry | Canonical slug from `registry/taxonomy.yaml` | `industry` |
| Entity type | Kind of object | own company, buyer, supplier, product, person, party role, opportunity, project, decision, intelligence note | `entity_type` (SQL `entities.entity_type` for buyers, suppliers, products) |
| Lifecycle stage | Where the item is in its lifecycle | Record status (e.g., opportunity `intake` … `won`/`lost`; decision `proposed`/`active`/`superseded`) | `status` / `state` |
| Provenance tier | How well a fact is supported | `verified`, `reported`, `inferred` | `provenance_tier` |
| Confidentiality tier | Who may see the item | `Public`, `Internal`, `Confidential-NDA`, `Restricted` (section 11) | `confidentiality_tier` |

Rules:
- Filter and search by combining facets (for example `own_company_id` + `country_code` + `domain`), rather than relying on one hierarchy.
- Unknown facet values are recorded as `unknown`, never guessed.

## 9. Controlled vocabulary (broader, narrower, related terms)

Product and capability entries in `registry/products.yaml` may use thesaurus-style relationships (optional):

| Field | Thesaurus relation | Meaning |
|---|---|---|
| `broader_term` | BT | The more general `PRD-*` concept this entry falls under, or null |
| `narrower_terms` | NT | More specific `PRD-*` concepts under this entry |
| `related_terms` | RT | `PRD-*` concepts that are associated but not broader or narrower |

Rules:
- Use canonical `PRD-*` IDs, and keep relationships reciprocal where possible (if A lists B as narrower, B names A as broader).
- Mark new or unconfirmed relationships as provisional (`vocabulary_status: provisional`) until the owner confirms them.
- Adding or changing taxonomy relationships needs owner approval (`policies/security-approvals.md`).
- Use these relationships to widen or narrow retrieval (for example include narrower products when searching for a broader capability).

## 10. Retention and disposition

Every record carries a `retention_class` that says how long it is kept and what happens afterwards. Retention periods are internal defaults; the owner approves any change, and deletion always needs explicit human approval.

| `retention_class` | Keep for | Typical records | Disposition at end |
|---|---|---|---|
| `permanent` | Indefinitely | Canonical registry entries, active policies, decisions that set lasting rules, won-project records needed for reference | Review periodically; never delete automatically |
| `project_plus_5y` | Project end date + 5 years | Delivery plans, project correspondence summaries, contracts summaries | Propose archive or deletion to the owner |
| `tender_plus_2y` | Tender deadline or outcome + 2 years | Opportunity records, tender notices and documents, bid/no-bid material | Propose archive or deletion to the owner |
| `ephemeral_90d` | 90 days | Short-lived monitoring hits, drafts, transient batch outputs | Propose deletion to the owner |

Rules:
- Set `retention_class` when a record is created; if unsure, use the longer class and flag it for review.
- Records under legal hold, dispute, or audit are kept regardless of class until the owner releases them.
- Agents never delete or archive on their own; they list records due for disposition and ask the owner.
- `retention_class` appears in `templates/*.md`, `schemas/decision.schema.json`, and `db/neon-schema.sql`.

## 11. Confidentiality tiers

| `confidentiality_tier` | Meaning | Handling |
|---|---|---|
| `Public` | Already public information (official publications, public tender notices, public websites) | May be quoted with source |
| `Internal` | Internal business information not meant for outsiders | Keep inside the hub and approved internal tools |
| `Confidential-NDA` | Information covered by an NDA or commercial confidentiality (supplier pricing, bid details, partner terms) | Share only with people authorized for that own company; never send externally without approval |
| `Restricted` | Highly sensitive information (credentials pointers' targets, personal data, legally restricted material) | Access only by the owner or explicitly authorized staff; never copy to cloud or public locations if stored locally |

Rules:
- Classify every record and note; if unknown, treat it as `Internal` until classified, and as `Confidential-NDA` if it contains bid, pricing, or partner terms.
- A combined output takes the highest tier of its inputs.
- Cross-company isolation: see `policies/security-approvals.md`.

## 12. Source-signal tracking (bibliometric view)

Treat sources like cited works: a source that is often cited in useful outcomes is a stronger signal.

- For each subscription in `catalog/subscriptions.yaml`, optional `signal_metrics` record:
  - `cited_in_opportunities`: number of opportunities that cite this source.
  - `cited_in_wins`: number of won opportunities or projects that cite this source.
  - `last_useful_hit`: date the source last produced an item that was used.
- Review signal metrics periodically. Propose pausing or retiring low-signal feeds (no useful hits for a long period, never cited) to the owner; changes to subscriptions need owner approval.
- Zero-hit queries in telemetry (`zero_hit_queries` in `telemetry/schema.json`) show gaps and can feed new subscription candidates (see `evals/README.md`).

## 13. Classification Governance

Rules for assigning `sector`, `domain`, and `industry` tags and other labels. Domain-neutral: applies to every operating company, country, and domain.

### 13.1 Controlled taxonomy

- `registry/taxonomy.yaml` (schema `schemas/taxonomy.schema.json`) holds the canonical controlled vocabularies for `sectors`, `domains`, and `industries`.
- Each term has a kebab-case `slug` (the value used in tags), `label`, `description`, `aliases` (variants and spellings to normalize, for example `defence` -> `defense`), optional `broader_term`, `status` (`active`, `provisional`, `deprecated`), and Business Ontology metadata.
- Each dimension includes the sentinel term `unclassified`.
- CI checks that the taxonomy is valid and that every `sector`, `domain`, and `industry` tag in the registries and `catalog/subscriptions.yaml` is a canonical slug. An alias used as a tag is reported with the canonical slug to use instead.
- **Crosswalk metadata:** internal kebab-case slugs remain the primary tags agents use. The optional `standard_codes` (with **UN ISIC Rev. 4** as the primary international crosswalk, because GICS and ICB exclude government and defense buyers and SIC is legacy) and `economic_tier` are optional crosswalk metadata only. They are never used as raw tags in records, and a term with no sound mapping simply omits them.

### 13.2 Routine classification vs taxonomy creation/discovery

| | Routine classification | Taxonomy creation/discovery |
|---|---|---|
| Who | Any agent, during intake and tagging | Periodic review, proposed by agents, approved by the owner |
| What | Assign tags **only** from `registry/taxonomy.yaml` | Review items tagged `unclassified` and their `proposed_tags`, cluster similar proposals |
| If no term fits | Use `unclassified` and record the free-text idea in `proposed_tags` | Promote a cluster to a new term (or alias) **only through a reviewed pull request** |
| Never | Invent a new slug, or write a `proposed_tags` value into a tag field | Add terms directly during intake |

- Normalize aliases to the canonical slug before storing (for example `transport & shipping` -> `transport-and-shipping`).
- Deprecated terms are kept for history but not assigned to new items; move existing items to the replacement term.
- `proposed_tags` is a list of free-text suggestions. It is evidence for discovery, not a classification.

### 13.3 Types of classification fields

| Type | Meaning | Fields |
|---|---|---|
| **Binary** | Exactly one of two outcomes | Relevant vs noise (email/source filtering); go vs no-go (bid decision) |
| **Multi-class** | Exactly one value from a fixed set | `org_type`, `confidentiality_tier`, `retention_class`, `status` |
| **Multi-label** | Zero or more values at once | `domains`/`domain`, `industries`/`industry`, and `sectors` when an item spans several segments |

Evaluate each type with metrics suited to it (see `evals/README.md`, task-specific classifier metrics).

### 13.4 Classifier provenance and confidence

Records or tags produced by classification may carry:

| Field | Meaning |
|---|---|
| `classified_by` | `human`, or the model or rule version that assigned the label (for example `<model-or-rule-version>`) |
| `classification_confidence` | Number from `0.0` to `1.0` |
| `needs_review` | `true` when confidence is below the task's review threshold, or when the tag is `unclassified` |

- Keep these fields so labels stay auditable and different classifiers or versions can be compared on the same items.
- Low-confidence and `unclassified` items go to a human review queue; do not silently accept them.
- Run counts can be logged in telemetry under `classification_metrics` (`telemetry/schema.json`).


### 13.5 Hierarchical classification

- Classify **top-down within each taxonomy dimension** (`sectors`, `domains`, `industries`), following `broader_term` from the top-level branch toward the leaves.
- Assign the **deepest approved term supported by evidence**.
- If the correct branch is clear but the leaf is not, **stop at the branch term**. Never guess a leaf.
- Use `unclassified` only when even the top-level branch is unclear, and record the free-text idea in `proposed_tags` (section 13.2).
- Ancestors are inferred through `broader_term` during search and rollup; do not store parent tags separately (see `policies/agent-operations.md`, section 10).
- Evaluation of hierarchical labels uses the partial-credit metric in `evals/README.md`.

### 13.6 International classification standards

Each classification family answers a different question. Do not substitute one for another. The master map is `catalog/classifications/standards-registry.yaml` (on-demand).

| Question | Standard | Governs |
|---|---|---|
| What economic activity does an organization perform? | **UN ISIC Rev. 4** (primary global); NACE Rev. 2 (EU), NAICS 2022 (North America), GICS/ICB (commercial equity), SIC (legacy) | `industry` crosswalks (`standard_codes`) |
| What physical goods are traded or cleared through customs? | **WCO HS 2022**: chapter (2 digits), heading (4), subheading (6, stored without dots, e.g. `852610`); optional national 8/10-digit tariff extensions | `product_codes.hs_2022_*`, `hs_national_codes` |
| What product or service is it, across goods and services? | **UN CPC Ver. 2.1**, which bridges ISIC Rev. 4 and HS 2022 | `product_codes.cpc_v21`, `standard_codes.cpc_v21` |
| How is it classified in procurement and tenders? | **UNSPSC** and **EU CPV** | `product_codes.unspsc`, `product_codes.cpv` |
| Is it a defense item or dual-use controlled? | **NATO Stock Number (NSN)** and **ECCN** (optional) | `product_codes.nsn`, `product_codes.eccn` |
| Reference codes | ISO 3166-1 countries, ISO 4217 currencies, ISO 8601 dates/times, SI/ISO 80000 units | `country_code`, `currency`, dates, units |

- Internal kebab-case slugs (`sector`, `domain`, `industry`) remain the tags used in records. International codes are crosswalk metadata.
- **Never guess a code.** Assign an international code only when it is verified against the authoritative source or the Neon reference table; otherwise omit it and explain in `mapping_note`. Mark approximate mappings in `mapping_note`.
- HS codes are stored as digit strings without dots. Chapter `77` is reserved for future WCO use.

**Git spine vs Neon full tables**

- **Git spine (on-demand):** `catalog/classifications/isic-rev4-sections.yaml` (21 ISIC sections and 88 divisions) and `catalog/classifications/hs-2022-chapters.yaml` (21 HS sections and chapters 01-97). Small, reviewable, and version-controlled.
- **Neon full reference tables (schema v13):** `ref_classification_codes` holds full hierarchies (for example all HS headings and 6-digit subheadings, and all ISIC groups and classes); `ref_classification_crosswalks` holds mappings between standards. These tables are global, non-tenant reference data.
- Git remains the source of truth for the spines and registry `product_codes`; Neon reference tables support lookup and search.

## 14. Metadata subtypes and rights

Metadata on intelligence notes and source records is organized into five standard classes. All fields below are optional unless stated otherwise. Domain-neutral.

| Class | Purpose | Fields |
|---|---|---|
| **Descriptive** | Discovery and identification | `title`, `summary`, `format`, dimension tags (`own_company_ids`, `country_code`, `sector`, `domain`, `industry`), `entity_ids`, `language` (ISO 639-1, e.g. `en`, `bn`) |
| **Structural** | How a compound source is put together (attachments and parts) | `attachments`: list of `{name, mime_type, storage_uri, content_hash}`; the raw files stay in their storage route (`catalog/storage-routing.yaml`) |
| **Administrative** | Managing the resource: type, integrity, life cycle | `mime_type`, `page_count`, `content_hash` (SHA-256 of the normalized content, 64 lowercase hex characters), `retention_class`, `confidentiality_tier`, `captured_at`, `captured_by` |
| **Provenance** | Where the information came from and how it changed | `source`, `published_at`, `effective_date`, `provenance_tier`, `publisher`, `author`, `dateline`, `article_type` (`breaking_news`, `report`, `tender_notice`, `official_release`, `analysis`, `opinion`, `correspondence`, `other`), `source_role` (`primary` \| `secondary`), `canonical_url`, `supersedes_note_id`, `correction_note` |
| **Rights** | Who may use or share the content | `rights_status`: `public`, `licensed`, `confidential`, `unknown` |

Rules:
- `source_role: primary` means the original issuer, an official publication, or a first-hand account; `secondary` means a source that reports or summarizes another source. Prefer primary sources (section 5).
- `rights_status` is separate from `confidentiality_tier`: rights describe permission to use or redistribute the content; confidentiality describes who inside the organization may see it. When `rights_status` is `unknown`, do not redistribute the content outside the organization.
- `canonical_url` is the normalized source URL (tracking parameters and fragments removed).
- Opinion pieces and analysis are labelled with their `article_type`; do not treat them as factual reports.

## 15. Deduplication and correction lineage

- **Exact duplicate:** if a new item has the same `canonical_url` or the same `content_hash` (SHA-256) as an existing note **within the same `own_company_ids` scope**, it is a duplicate. Do not store a second copy. Record the duplicate against the existing note (for example in the run log or telemetry) and link any new source reference to the existing note.
- **Near-duplicate:** items that are substantially the same but not identical, such as wire-service syndication, a forwarded or re-sent email, or a lightly edited repost, are stored only if they add something, and are linked to the canonical copy with `duplicate_of`. Do not store unlinked copies.
- **Updates, corrections, retractions:** store the new version as a new note with `supersedes_note_id` pointing to the earlier note and `correction_note` describing what changed. Never overwrite the earlier note, so the audit history stays readable. Later analysis uses the latest version and can still trace earlier ones.
- `duplicate_of` and `supersedes_note_id` must not point to the note itself.
- Deduplication is scoped per own company: different own companies may hold separate notes for the same public source, following the cross-company isolation rules (`policies/security-approvals.md`). Database indexes on `content_hash` and `canonical_url` are therefore lookup indexes, not unique constraints.

## 16. Data types, currencies, units, and timestamps

Domain-neutral formats for stored values, so records can be compared, summed, and searched reliably.

| Kind | Format | Rule |
|---|---|---|
| Currency | ISO 4217, 3 uppercase letters (`^[A-Z]{3}$`), e.g. `USD`, `BDT`, `EUR` | Store every monetary amount together with its currency. Never sum or compare mixed currencies without an explicit FX rate and the date of that rate. |
| Physical quantities | SI/ISO units (e.g. `km`, `kg`, `MHz`, `kW`) | Never store a bare number without an explicit unit. Convert to one unit before comparing. |
| Dates | ISO 8601 `YYYY-MM-DD` | Use for calendar dates such as `effective_date`, `verified_at`, project start/end. |
| Timestamps | ISO 8601 with time zone: `YYYY-MM-DDTHH:MM:SS±HH:MM` or `Z` | Required whenever the time of day matters. |
| Tender submission deadlines | Date plus time and explicit time zone | Always record the time zone stated by the buyer (e.g. `2026-03-15T12:00:00+06:00`). If the source gives no time zone, record the source's stated zone as unknown and flag it; do not assume one. |

Rules:
- `opportunities.currency` is checked in the database (`CHECK (currency IS NULL OR currency ~ '^[A-Z]{3}$')`, schema v8).
- `opportunities.deadline` is stored as a `date` in SQL; keep the exact submission time and time zone in the opportunity record (`templates/opportunity.md`) or the source note.
- Report times to people in the relevant local time zone and name the zone.

## 17. Knowledge Management

How the hub captures, keeps, hands over, and protects organizational knowledge. Domain-neutral.

### 17.1 Tacit and explicit knowledge

- **Explicit knowledge** is written down and structured: registry entries, records, intelligence notes, decisions, policies, and domain packs.
- **Tacit knowledge** is know-how held by people: how a buyer or process really works, judgement from experience, relationships. It is easily lost when people change roles.
- Turn tacit knowledge into explicit knowledge through lessons-learned reviews (`templates/lessons-learned.md`, `LL-<YEAR>-<SEQ>`) and handover notes, without recording personal data that is not needed.

### 17.2 Mandatory capture at close

- **Tender close:** when an opportunity ends as `won`, `lost`, `no_bid`, or `cancelled`, capture a lessons-learned review linked to the `OPP-*` (and the bid/no-bid `DEC-*` if any).
- **Project close:** when a project is completed or closed, capture a lessons-learned review linked to the `PRJ-*`.
- Record the outcome type, dimension tags (canonical taxonomy slugs), author, and capture date. Proposals for policy or rubric changes go into "Actionable Policy / Rubric Updates" and are applied only through a pull request with owner approval.

### 17.3 Pre-departure knowledge handover

When a person's active role ends or changes (`party_roles`: `status` becomes `ended` or `valid_to` is set), complete a handover checklist before access is removed:
1. List open opportunities, projects, decisions, and tasks the person owns, and name the new owner for each.
2. Capture undocumented know-how: key buyer, supplier, and stakeholder relationships (by canonical ID and role), recurring processes, and pending commitments.
3. Confirm where their records and files are stored and that links still resolve.
4. Update `party_roles` (close the role, keep history) and review access rights tied to the ended role.
5. Store the handover as a lessons-learned or handover note with the right `confidentiality_tier`.

### 17.4 Knowledge protection

- Every lessons-learned review and handover note carries a `confidentiality_tier`. Default to `Internal`; use `Confidential-NDA` for bid, pricing, or partner terms, and `Restricted` for personal or legally restricted content.
- Share knowledge only within the own company scope it belongs to, following the cross-company isolation rules (`policies/security-approvals.md`).
- Do not copy restricted knowledge to cloud or public locations if it is stored locally.

## 18. Thesaurus standards (ISO 25964)

`registry/taxonomy.yaml` follows ISO 25964 thesaurus conventions for its relationships. Domain-neutral.

| ISO 25964 relation | Field | Meaning |
|---|---|---|
| Preferred term | `slug` (+ `label`) | The canonical value used in tags |
| **UF** (Used For) | `aliases` | Non-preferred terms, variants, and spellings that point to the preferred canonical slug (for example `defence` UF of `defense`) |
| **BT** (Broader Term) | `broader_term` | The single broader term in the same dimension |
| NT (Narrower Term) | derived | Terms whose `broader_term` is this term |
| **RT** (Related Term) | `related_terms` | Related terms in the same dimension that are neither broader nor narrower |
| **SN** (Scope Note) | `scope_note` | When to apply, or not apply, the term |
| Replacement | `replaced_by` | For a deprecated term, the canonical slug to use instead |

Rules:
- **Single-parent hierarchy:** each term has at most one `broader_term`, which keeps clean trees and avoids polyhierarchy ambiguity. Cross-cutting concepts are expressed with `related_terms` (RT) and with multi-label tagging across facets (for example a record tagged with several sectors, domains, or industries), not with multiple parents.
- **Deprecated terms:** a term with `status: deprecated` must have `replaced_by` pointing to an `active` or `provisional` canonical slug in the same dimension, and not to itself. `replaced_by` is not allowed on non-deprecated terms. CI enforces both rules.
- Normalize UF terms to the preferred slug before storing.
- Add a `scope_note` when a term could be confused with another term or with the same word in another dimension.

## 19. Core Hub Glossary (Domain of Discourse)

Overloaded terms used in this hub, with the meaning intended here. Domain packs may add their own glossaries for domain-specific terms.

| Term | Meaning in this hub | Do not confuse with |
|---|---|---|
| **platform** | A software or cloud service the hub uses or integrates with (`catalog/platforms.md`, `catalog/platform-capabilities.yaml`), such as GitHub or Neon | A naval or defense hardware platform, such as a ship, vehicle, or aircraft type, which is described in domain packs and product records |
| **agent** | An AI assistant or automated worker acting in this repository under `AGENTS.md` | A local commercial sales agent or representative of a supplier, which is a party role (`role_type: local_agent`) |
| **lot** | A tender package or lot: a separately priced or awarded part of a tender | A physical production batch of goods |
| **vessel** | A ship or boat, such as a naval or coast guard vessel, described in maritime domain packs | A container or recipient in other contexts |
| **defense** | A taxonomy slug that exists separately in each dimension: sector `defense` (buyer or market segment), domain `defense` (subject area), industry `defense` (commercial industry). See the `scope_note` of each. | Treating the three as the same concept; the spelling `defence` is a UF alias |
| **party** vs **role** | A **party** is a person or organization with one immutable canonical identity (`PER-*`, `OWN-*`, `ENT-*`). A **role** is a time-bounded relationship a party holds (`ROLE-*`). | Giving a person a new identity when their role changes |
| **entity** vs **company** | An **entity** is any registered object in the Business Ontology; in SQL, `entities` holds buyers, suppliers, and products (`ENT-BUY-*`, `ENT-SUP-*`, `PRD-*`). A **company** usually means one of our own operating companies (`OWN-*`, `registry/companies.yaml`). | Calling a buyer or supplier "our company"; use "own company" for `OWN-*` |

## 20. Controlled relation vocabulary

Relationships between objects are stored as semantic triples: **subject -> predicate -> object** (`entity_edges` in `db/neon-schema.sql`: `from_id`, `relation`, `to_id`).

- `registry/relations.yaml` (schema `schemas/relation.schema.json`) is the canonical controlled vocabulary of predicates, for example `parent_of`, `supplies`, `manufactures`, `procured`, `bid_on`, `won`, `local_agent_for`, `pursues`, `partners_with`.
- Each predicate records its `inverse`, whether it is `symmetric`, the `allowed_subject_types` and `allowed_object_types` (`OWN`, `ENT-BUY`, `ENT-SUP`, `PER`, `PRD`, `OPP`, `PRJ`, `DEC`), `aliases` (non-preferred variants such as `vendor_of` for `supplies`), `status`, and optional `replaced_by`.
- **Agents must only use approved predicates** (`status: active` or `provisional`). Normalize aliases to the canonical predicate. Check that subject and object types are allowed.
- Never invent a predicate. Propose a new one through a reviewed pull request with owner approval.
- A deprecated predicate must name its replacement in `replaced_by`; move existing edges to the replacement.
- CI validates the vocabulary (unique snake_case predicates, alias collisions, inverse references, deprecated predicates, symmetric inverses).

## 21. Granularity standards

Rules for when to split one record into several, and when to merge duplicates, are in `policies/master-entity-registry.md`, section 6 (Granularity Standards: split vs merge rules). They cover products, multi-lot tenders, organization units, intelligence notes, and merges.

## 22. Content lifecycle and discoverability

### 22.1 Content state

Intelligence notes and knowledge records may carry `content_state`, which describes the record's editorial life cycle. It is **separate** from opportunity or project workflow `status` (`intake`, `pursuing`, `won`, and so on).

| `content_state` | Meaning |
|---|---|
| `draft` | Being written; not yet checked. Default for new notes. |
| `reviewed` | Checked by a person or a review step, not yet in general use. |
| `active` | Current, reliable content that agents may rely on and surface in answers. |
| `superseded` | Replaced by a newer record; kept for history and linked to its replacement. |
| `archived` | No longer current; kept under its `retention_class`. |

- `steward` is the content owner accountable for the record being correct and current.
- Typical flow: `draft` -> `reviewed` -> `active` -> `superseded` or `archived`. Do not delete superseded or archived records; deletion always needs owner approval.

### 22.2 Minimum discoverability checklist

Before a note moves to `active`, it must have:

1. `title`
2. `summary`
3. canonical `entity_ids` (or an explicit note that no entity applies)
4. canonical taxonomy slugs for `sector`, `domain`, and `industry` (or `unclassified`)
5. `provenance_tier` (or `verified_at`)
6. `source` (type and reference)
7. `confidentiality_tier`

If any item is missing, keep the note as `draft` or `reviewed` and record what is missing.

## 23. Universal metadata application profile (PHA-92/93, proposed)

**Intelligence goal:** answer what entities participate in a sector, who currently works in a particular organization/unit, which public bodies hold specific sector mandates, and who held an office during a historical interval. Extend the same pattern to every object kind and domain. PHA-85/86 supplies the identity/role foundation; metadata classification and evidence-bearing relationships must not be collapsed into identity or simple keywords.

### 23.1 Metadata layers and intake contract

Use a core application profile with object-type extensions, not one flat table of compulsory fields for every file or person. Reuse existing authoritative sources and the OIH UID ledger; metadata can be carried in native structured records or a linked sidecar/index when source format is not editable. Do not allocate a new business identity for a document mention, a role change, name change, or translated name. Fields below are target contracts to be implemented in PHA-93/94, not permission to add unknown keys to the existing schemas.

| Layer | Information to capture | Scope |
|---|---|---|
| Identity | UID, native/external identifiers with scheme and issuer, object kind, source locator | Every registered object, including documents, files, concepts, software and assertions |
| Description | Preferred name/title, description where useful, language-tagged labels, alternate names, summary | Object-appropriate; retain original spelling |
| Classification | References to controlled concepts by scheme, version and code/UID; facet, mapping relation and evidence | Multiple independent facets; only applicable to object |
| Relationships | Subject UID, controlled predicate/role, object UID, context, company viewpoint and jurisdiction where relevant | Independent evidence-bearing assertion, not a string tag |
| Time | Effective start/end, date precision, recorded timestamp, publication/source date, checked timestamp, review due if relevant | Distinguish actual validity from what the hub knows |
| Provenance | Source/evidence UID or exact locator, publisher, cited page/section, extraction method, assertion status, steward | Each material fact, not just each document |
| Governance | Rights, confidentiality, retention, content state, schema/profile version | Reuse current policy; minimize personal data |

Maintain unknown, not applicable, not collected and conflicting evidence as distinct states in the future schema; do not manufacture exact dates or values. For legacy schemas use their existing allowed null/unknown/unclassified and proposed_tags mechanisms with a documented gap rather than invalid values. For high-volume files/folders, derive only deterministic technical metadata from the existing UID/locator and add semantic tags when actually useful and supported. No redundant manual records or unrestricted raw data copy.

### 23.2 Independent dimensions and qualified assertions

- Organization kind (ministry, authority, corporation, association, research institute, organizational unit, etc.) is separate from legal personality, ownership/control, commercial role, market sector, economic activity, product class and geography. Resolve legal identity only with evidence.
- Sector participation is not identical to ISIC economic activity. A port authority, shipping operator, shipyard, customs office, training institute and supplier may all relate to maritime, but in different ways. A regulator of garments is not a garment manufacturer. Multi-valued assignments must retain the relationship kind (operates_in, supplies_to, serves, regulates, licenses, promotes, etc.) and applicable context. These names are design examples, **not** additions to the approved predicate registry.
- A person's occupation, actual appointment, employer, unit, office/post, rank or professional function are separate. Shared post/function definitions differ from the actual post belonging to a particular institution. Current and former appointments must not overwrite one another.
- A government mandate must identify the authority, function, regulated object/industry, jurisdiction, legal or official administrative basis, extent of responsibility, effective period and provenance. Distinguish regulation, inspection, licensing, policy-making, trade promotion and industry representation. COFOG is a government-purpose classification, not proof of legal authority.
- Person and software-agent roles follow contextual identity principles. A document about an industry is not an organization operating in it; a mention, classification and verified relationship are separate.
- For each external mapping record use scheme and edition plus code, mapping relationship (exact/broader/narrower/related/unmapped), mapping evidence and date. Preserve existing ISIC Rev.4 assignments; do not replace codes with Rev.5 until a reviewed crosswalk establishes meaning. Use scheme-qualified identifiers, not identical labels as proof of equality.
- Keep candidate/reported/inferred facts distinct from confirmed facts. Multiple independent sources may disagree; retain claims and review rather than silently choose one. Historical and current facts must be retrievable separately.

### 23.3 Temporal and evidence rules

Use half-open intervals [valid_from, valid_to) where dates are established, with explicit precision/unknown boundaries when the source is incomplete. A missing end is not by itself proof that an appointment is still held: record whether the source affirmatively supports an ongoing assignment and how recently it was checked. A current-role query must distinguish confirmed current, last-known, ended, and unknown. A historical year query uses interval overlap, not just a snapshot at the year's first day. Preserve recorded-time revisions/retractions and select latest known revision before filtering effective time. Do not conflate publication date with start date. Mark unresolved conflicting records and identify coverage gaps; absence of a row is not evidence of absence.

For public officials and professionals collect public official name/title/organization/appointment details relevant to the question only. Prefer official gazettes and appointment/transfer notices, institutional directories, statutes and allocation-of-business instruments; distinguish official statements from secondary reporting. Store no private addresses, personal numbers, credentials or unnecessary personal details. Never treat a scraped directory or old news report as a complete current staff roster.

### 23.4 Standards profile and implementation

| Reference | Application |
|---|---|
| [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) and [W3C DCAT 3](https://www.w3.org/TR/vocab-dcat-3/) | Reusable descriptive terms and dataset/service discovery; DCAT is for catalogs, not a universal party ontology. |
| [W3C ORG](https://www.w3.org/TR/vocab-org/) and [PROV-O](https://www.w3.org/TR/prov-o/) | Organizations, distinct units, posts, membership and provenance/qualified associations. |
| [SKOS](https://www.w3.org/TR/skos-reference/) and existing ISO 25964 conventions | Controlled concept schemes, language labels, aliases, hierarchy and crosswalks; preserve existing single-parent canonical taxonomy until reviewed extension. |
| [OWL-Time](https://www.w3.org/TR/owl-time/) | Temporal intervals and date precision, combined with repository effective/recorded-time revision logic. |
| [UN ISIC Rev.5](https://unstats.un.org/unsd/econstats/classifications/isic) and existing Rev.4 | Economic activity classification, edition-specific, not a regulatory mandate or occupation. |
| [ILO ISCO-08](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-occupation/) and optional ESCO | Occupation and skill concepts, not proof of actual appointments. |
| [UN COFOG](https://unstats.un.org/unsd/econstats/classifications/family/detail/4) | Government purpose/function classification; review edition and ongoing revision before adoption. |
| [ELI](https://eur-lex.europa.eu/eli-register/what_is_eli.html) | Optional legislative metadata design reference; not a claim that Bangladesh publishes ELI identifiers. Use actual local official identifiers. |
| ISO/IEC 11179 and ISO 8000 | Metadata registry semantics and quality; see existing standards programme, no compliance claim. |
| [LinkML](https://linkml.io/linkml/), JSON Schema, RDFLib, [SHACL](https://www.w3.org/TR/shacl/) / pySHACL | Reuse existing validators and evaluate generation/semantic projection on small fixtures; no new parallel authoritative schema store. |
| [OpenRefine](https://github.com/OpenRefine/OpenRefine) | Optional local reconciliation/cleaning; proposed matches require reviewed evidence, not automatic merging. |

Official reference scope checked 2026-12-25. PHA-81 owns edition/rights catalogue verification. No additional services or dependencies are adopted here. Use Git for governed definitions, existing Neon for structured query projections, existing Python validation, and hybrid SQL/graph/text retrieval. Do not install paid graph/catalogue services.

### 23.5 Competency-query acceptance criteria

| Query | Required path and acceptance |
|---|---|
| Which types of organizations/persons participate in maritime? | Controlled maritime concept + typed sector-participation assertions + subject kind; group by kind, distinguish operators, regulators and suppliers, show evidence and unknown coverage. |
| Who currently works in port authorities? | Port-authority kind or verified classification -> actual institution/unit -> appointment/membership/post -> person -> effective and recorded date; distinguish current from last-known, cite public official source and date; no claim of exhaustive roster. |
| Which government agencies are responsible for garments? | Garment industry concept -> qualified mandate -> institution -> function/jurisdiction/legal basis/effective date; distinguish manufacturing, regulation, inspection and promotion; never infer mandate from co-occurring tags. |
| Who held Home Affairs ministerial office during 2021? | Country/jurisdiction -> ministry -> specific ministerial post -> appointment -> person; overlap 2021-01-01 through 2022-01-01 exclusive; return all evidenced incumbents including acting status if supported, not guessed full-year tenure. |

These four tests are the minimum acceptance suite for PHA-95. PHA-96 will create a small public-source pilot only after schemas and query contracts are implemented; no actual officeholder, staff, sector or mandate facts are asserted here. PHA-93 schema/validation, PHA-94 typed classification/mandate assertions and PHA-95 retrieval remain implementation tasks.

### 23.6 PHA-97: machine-readable intake profile v1

`schemas/object-metadata.schema.json` and `scripts/validate_metadata.py` implement the first narrow collection contract for already-registered objects. Validate an authorized local intake JSON document with `python scripts/validate_metadata.py --input path/to/intake.json`. Without --input the command checks the schema itself. The profile is a transient validation envelope, not a competing object registry; do not commit private intake payloads or duplicate canonical identities. It requires a registered object UID, source-backed language labels, steward, confidentiality tier and three separate facets (sector, domain, industry). Each known concept references its exact active taxonomy UID and current concept version with evidence. Multiple distinct concepts are allowed; conflicting alternative concepts are explicitly flagged. Unknown, not_collected and not_applicable require an explanation and no values. Unclassified is not a known concept in this envelope. Source references/capture timestamps and provenance tiers are structurally checked; a source UID, if provided, must resolve. No factual verification, automatic classification, full BCP 47 validation, legal mandate, temporal assertion or persistence is performed. Historical versions and typed assertions require PHA-94; executable competency queries require PHA-95. PHA-96 remains the public-source pilot. CI runs schema validation and seven focused tests; no new dependencies.

### 23.7 PHA-94 — typed intelligence intake (first increment)

`scripts/intelligence_assertions.py` validates a transient, evidence-bearing assertion envelope via JSON Schema 2020-12 and typed subject/object checks. Run `python scripts/intelligence_assertions.py --input path/to/assertion.json` privately; no argument checks the schema contracts. Resolve actual registered parties, functions, posts and active/provisional taxonomy concepts through the existing ledger and contextual catalogue. Four intake types: sector_participation (explicit participation kind), government_mandate (function, legal basis and mandate kind), appointment (person to actual post; substantive/acting/interim/unknown), professional_function (person to shared function, not an appointment or international occupation code). These intake discriminators are NOT new canonical relation predicates; do not write them into entity_edges or infer factual authority. Jurisdiction and legal-basis locators remain evidence references, not verified jurisdiction identities. A confirmed designation requires evidence marked verified; validation does not verify the source itself. Dates are half-open when known, unknown start/end allowed, recorded timestamp must not precede evidence capture, and ongoing requires an affirmative check date. An ongoing check is last-known evidence, not proof of present employment. The two new provisional local terms maritime (sector) and garment-manufacturing (industry) have no asserted external crosswalk. No existing tags are remapped or actual facts created. PHA-94 still needs versioned classification, canonical assertion/revision persistence, external classification code validation, controlled jurisdiction and public mandate functions; PHA-95 query/retrieval and PHA-96 real-source pilot remain separate. Reuse existing dependencies; nine focused synthetic tests.

### 23.5 Canonical source and assertion register (PHA-99 / PHA-95)

`catalog/intelligence-assertions.json` is the authoritative Git register for this first public-source assertion collection. It has three independently identified collections: sources (publisher, exact HTTPS locator, date and date meaning), stable assertions (canonical subject UID, predicate discriminator, object UID, jurisdiction, qualified scope) and immutable numbered revisions (effective interval, known/recorded timestamp, status and registered evidence UIDs). The portable container schema is `schemas/intelligence-assertions.schema.json`; typed predicate and reference validation is in `scripts/intelligence_assertions.py`. Add new records through the universal identifier allocation procedure. Keep source and revision UIDs stable; reuse exact source URLs and append a revision to correct status, dates or evidence. If the underlying qualified identity changes, retract the old assertion and record a new one. Do not add parallel person-to-post facts here; appointments belong in the contextual assignments catalogue and its revisions.

The first verified-source batch contains Chittagong, Mongla and Payra port authorities, the shared port administration function and three geographically scoped legal-mandate assertions. Source identities cite the official Ministry of Shipping agency list and the relevant provisions of each port authority act. The data records the text-supported remit, not actual commercial operation, current legal validity, or a buyer role. Exact effective dates and current amendment/coverage review are not collected; unknown intervals remain unknown. The initial jurisdiction is ISO 3166-1 alpha-2 BD; full jurisdiction hierarchy and edition-specific international classification code resolution are later increments.

Collection and retrieval:
- Resolve or create the neutral organization in `catalog/contextual-parties.json` (country and organization kind are optional metadata; organization kind is not an economic activity or role). Reuse legacy UID if already represented; do not infer equivalence from similar names.
- Register each source, link its UID to the evidence, and record its capture timestamp; confirm only the supported proposition and retain uncertainty.
- Run `python scripts/intelligence_assertions.py` to check references and structure. Run `python scripts/intelligence_assertions.py --base-ref main` to check historical records were not rewritten; the comparison is also in CI.
- Example read-only query: `python scripts/intelligence_assertions.py --known-at 2026-12-25T12:00:00Z --jurisdiction-ref BD --predicate government_mandate --object-uid OIH-0000000989-TAX-GLB-TAXONOMY-SECTORS-MARITIME --valid-on 2026-12-25`. Results include subject labels where available, source links and a separate temporal support status. Latest known revision wins; retractions are omitted, uncertainty remains visible, and the output is not a full historical-officeholder or current-workforce query.
- Git remains the first reviewed public-source canonical register; projection to Neon and full source/competency coverage are separate PHA-99/95/96 work. Do not create a second master record in the database.

### 23.6 Edition-specific reference classifications and garments institutional pilot (PHA-99/96)

The existing standards register now includes ISIC Rev. 5 (UNSD), ISCO-08 (ILO) and COFOG 1999 (UNSD). `catalog/classifications/reference-codes.json` contains a deliberately limited eight-code public-source subset with edition, exact code string, level, label, source locator, verified date and registered standard UID. The universal identifier ledger assigns a separate UID to every code and edition. Preserve Rev. 4 and leading zeroes/dots; no equivalence is implied by similar labels across editions. Full hierarchy ingestion, edition crosswalks and Neon reference-table materialization remain separate work.

Run `python scripts/intelligence_assertions.py --classification ISIC_REV5 14`, `--classification ISCO_08 3152`, or `--classification COFOG_1999 04.5.2`. Unknown or unloaded pairs fail explicitly rather than guessing. These reference lookups are not an assertion about an actual party. The assertion schema supports three distinct predicates: economic_activity (organization/unit, primary/secondary/unspecified), occupation_classification (person or position in an evidenced work context), and government_function_classification (organization/unit, purpose classification). Each resolves a registered code UID of the corresponding scheme. A COFOG code never implies legal jurisdiction; an ISCO code never proves appointment; an ISIC code is not a buyer role. No automatic mappings to the collected institutions were asserted.

The garments pilot adds Department of Textiles (registration administration under Textiles Act 2018, sections 2 and 12) and Department of Inspection for Factories and Establishments (labour inspection of covered garment factories, supported by Labour Act inspection provisions, official LIMA portal and ILO RMG inspection checklist). These are two independently identified organizations, functions and mandates; applicability to a particular factory or special statutory regime is not established. Current applicability and effective end dates remain unverified. The Textiles Act's commencement on 1 October 2018 is supported by its date and immediate commencement clause. No employee, buyer/supplier role or code-level economic activity assignment is inferred.

Query the garments mandates with `python scripts/intelligence_assertions.py --known-at 2026-12-25T13:00:00Z --jurisdiction-ref BD --predicate government_mandate --object-uid OIH-0000000988-TAX-GLB-TAXONOMY-INDUSTRIES-GARMENT-MANUFACTURING`. Results identify evidence and preserve temporal uncertainty. This is a starting sample, not comprehensive government coverage.

### 23.7 Historical public officeholder retrieval (PHA-95)

Public appointments are position-scoped role assignments in the contextual catalogue, not person attributes or duplicate intelligence assertions. `RLD-PUBLIC-OFFICEHOLDER` requires a person and an independently identified position. A new term has a distinct assignment UID; a correction to an existing term appends a revision. Reuse existing ministry UID and person identity. Evidence references for these assignments must resolve to registered source records in `catalog/intelligence-assertions.json`. No commercial role or company scope is implied.

The first historical pilot uses the Ministry of Home Affairs former-ministers list (https://moha.gov.bd/pages/static-pages/6940329735ce18e1c055ef5f, updated 2026-06-17). It records five ministerial terms for three persons and one ministerial post under existing `ENT-BUY-BD-MHA`. The three separate terms for Asaduzzaman Khan share one person UID. Delegated ministerial responsibility, advisers and uncollected terms are outside this initial sample; absence is not evidence of vacancy. The original date-only reported endpoints are preserved; the reported end is treated conservatively as exclusive. Start-day results and unknown end dates are marked uncertain, not proof of exact handover time. Overlapping returned terms are flagged uncertain. This convention can underrepresent the last service day; refine with appointment and handover gazettes in later revisions.

Example: `python scripts/party_context.py --officeholders POST-BD-MHA-MINISTER --valid-on 2021-06-01 --known-at 2026-12-25T13:00:00Z`. Returns the person, position, organization UID, assignment, latest eligible revision, source and temporal status. A known-at timestamp earlier than collection yields no result; a retraction never resurrects an older revision. The historical answer describes source-supported officeholding, not a current officeholder.

### 23.8 Classification spine and maritime directory expansion (PHA-99/96)

The next collection batch retains the existing eight reviewed classification references and adds 41 top-level records: all 22 ISIC Rev.5 sections (A–V), all ten ISCO-08 major groups (0–9), and the nine previously absent COFOG 1999 divisions (01–10 complete). This is complete top-level coverage, not the full hierarchies. Source links and editions are recorded per code. Adds eight role-neutral Ministry of Shipping directory organizations (BIWTA, BIWTC, BLPA, BSC, Department of Shipping, Bangladesh Marine Academy Chattogram, National Maritime Institute and NRCC), three additional first-party sources, and three scoped sector participation assertions (DOS regulator, BSC operator, BIWTA service provider). The three existing ports are reused. Directory listing is evidence of identity, not legal subordination, current activity, or buyer role. Deep Sea Port Cell is not registered as a separate organization pending unit/parent evidence. Unknown effective intervals remain uncertain. 58 additive UIDs, all prior 1,048 entries preserved; 1,106 proposed total. Existing live database remains at 456 projected rows until this reviewed batch is merged and imported.

Full source import targets: the UNSD [ISIC Rev.5 source page](https://unstats.un.org/unsd/econstats/classifications/isic), including its structure CSV and latest explanatory-notes workbook (publisher reports update 3 November 2026); ILO [ISCO classification downloads](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-occupation/); UNSD [COFOG 1999 registry](https://unstats.un.org/unsd/classifications/Family/Detail/4). Preserve leading zeros and exact edition identifiers. Do not use the December 2022 ISIC consultation draft as the definitive adopted lower-level structure. Record source file version, checksum, hierarchy counts and exact keys before materializing. Existing public reference tables remain unchanged by this proposal. COFOG revision is in progress, not a replacement of the 1999 edition.

### 23.9 Full classification source staging (PHA-99)

Use the official publisher's exact edition source, not manually invented lower-level codes or a draft revision. Source entry points:

- ISIC Rev.5: https://unstats.un.org/unsd/econstats/classifications/isic (structure CSV; compare to UNSD registry https://unstats.un.org/unsd/classifications/Family/Detail/2095, 22/87/258/463 section/division/group/class).
- ISCO-08: https://ilostat.ilo.org/methods/concepts-and-definitions/classification-occupation/ (10/43/131/436 major/sub-major/minor/unit groups; filter other editions out).
- COFOG 1999: https://unstats.un.org/unsd/classifications/Family/Detail/4 (10/69/109 division/group/class, count corroboration https://www.dst.dk/en/Statistik/dokumentation/nomenklaturer/cofog).

Preserve original publisher bytes and normalize in a separate UTF-8 CSV with header `code,label,level,parent_code`. Preserve leading zeros and dots; use the publisher's explicit section relationship for ISIC divisions, never infer it from the numeric prefix. Root rows use an empty parent. This normalization is an explicit source-review step; the staging tool does not claim a raw-file-format adapter or verify that normalized content was faithfully derived from the supplied original.

Example operator command (after retrieving the raw official file and preparing normalized CSV):

```bash
python scripts/intelligence_assertions.py --stage-classification ISIC_REV5 /tmp/isic-normalized.csv \
  --publisher-file /tmp/isic-publisher.csv \
  --source-url 'https://unstats.un.org/unsd/econstats/classifications/isic' \
  --verified-on 2026-12-25 --summary
```

Omit `--summary` to return the review candidate catalogue and complete hierarchy edges. The staging result fingerprints both files, requires exact level coverage and valid parent keys, reports missing previously registered codes and conflicting labels/levels, and keeps previous canonical code rows verbatim. It writes nothing. Counts are completeness checks, not evidence of factual accuracy. Review original-vs-normalized provenance, conflicts and the full parent hierarchy before copying candidate code rows into the canonical register and running `python scripts/validate_ids.py propose` and validation/CI. Preserve existing IDs; never automatically overwrite labels in the deployed append-only projection. Durable parent-edge register/projection and bulk materialization are subsequent increments. The catalogue's global coverage remains `selected_codes_only` until all required schemes and hierarchy relations are actually loaded.
