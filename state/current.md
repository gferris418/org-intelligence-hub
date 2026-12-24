# Current State

Last updated: 2026-12-24 (Asia/Dhaka)
Updated by: Grok (capability and outcome registry)
Paper definition version: v0.3

## Summary

The private repository `org-intelligence-hub` holds the policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3), extended for multi-company, multi-country, multi-sector, and domain-neutral operation. The repository has been audited from the beginning and cleaned up. No business records (own companies, opportunities, suppliers, projects, decisions, intelligence notes) exist yet.

## Baseline (after audit, 2026-12-24)

- **Core:** domain-neutral policies, skills, templates, schemas, and SQL. Country/sector/domain knowledge lives in pluggable packs under `knowledge/domains/`. The starter pack is `knowledge/domains/bangladesh-maritime-gov.md`; its seeded buyers and products are in `registry/`.
- **Dimensions:** `own_company_id`, `country_code`, `sector`, `domain`, `industry` on registry entries, register records, templates, and SQL tables.
- **Ontologies:** Business Ontology metadata (`version`, `steward`, `source_of_record`, `verified_at`) on registry objects, opportunities, and projects; Decision Ontology fields on decisions (`templates/decision.md`, `schemas/decision.schema.json`).
- **Agent entrypoints:** `AGENTS.md` is the single source of truth; `CLAUDE.md` and `GEMINI.md` point to it. Skills use the layout `skills/<slug>/SKILL.md`.
- **Governance:** `CONTRIBUTING.md`, `.github/CODEOWNERS`, `.github/pull_request_template.md`. After the initial bootstrap, every change goes through a branch and a pull request; nobody pushes directly to `main`.
- **GitHub Free limits:** this is a private repository on GitHub Free, so GitHub does not enforce branch protection or blocking CODEOWNERS reviews (that needs GitHub Pro or a paid organization). Governance relies on the policy branch + PR workflow and the `Validate repository` CI check. See `CONTRIBUTING.md`.
- **Validation:** `scripts/validate.py` runs all checks (YAML/JSON syntax, canonical IDs, governance files and skills layout, JSON Schemas, internal Markdown links and repository paths, secret scan, platform capabilities catalog and freshness, platform integrations map). CI runs the same script on every pull request and push.
- **Platform tiers:** `catalog/platform-capabilities.yaml` records, for GitHub, Microsoft 365 Business Basic, Neon, Cloudflare, Linear, and Replit, the free/current-tier capabilities, paid-tier unlocks, upgrade triggers, and agent guidance, each with `verified_at: "2026-12-24"` and official `source_url`s. `catalog/platforms.md` has the human-readable comparison. `AGENTS.md` and `policies/agent-operations.md` require agents to check the file and use Free/Current-tier capabilities first. CI validates the file.
- **Integrations map:** `catalog/platform-integrations.yaml` maps five free/current-tier cross-platform integrations (`m365-to-hub`, `github-to-cloudflare-dashboard`, `github-pr-to-neon-branch`, `github-to-linear-sync`, `github-codespaces-dev`). Referenced from `catalog/platforms.md`, `AGENTS.md`, and `README.md`.
- **Freshness check:** `catalog/platform-capabilities.yaml` sets `review_interval_days: 90`; `scripts/validate.py` warns (without failing CI) when a platform's `verified_at` is older. A monthly freshness routine is noted in `catalog/platforms.md` but not scheduled yet.
- **Information science upgrades:** faceted classification, controlled vocabulary (`broader_term`, `narrower_terms`, `related_terms`; provisional relationships on the 4 seeded products), retention classes, four confidentiality tiers with cross-company isolation rules, retrieval precision/recall targets and a zero-hit query loop (`zero_hit_queries` in `telemetry/schema.json`), and source-signal metrics for subscriptions.
- **Party-Role model:** `registry/people.yaml` (`PER-<COUNTRY>-<SLUG>`) holds canonical person identities, and `registry/party-roles.yaml` (`ROLE-<YEAR>-<SEQ>`) holds time-bounded, overlapping role assignments for people and organizations. Both are empty (no records yet). Schemas: `schemas/person.schema.json`, `schemas/party-role.schema.json`. Rules are in `policies/master-entity-registry.md` (new file). `db/neon-schema.sql` is schema version 5 with `people` and `party_roles` tables. CI validates the new registries and their references.
- **Organization structure and influence:** optional `org_type` (11 organization kinds), `parent_org_id` (nested organization trees; never itself, no cycles; older buyer `parent` is its legacy alias), and `unit_type` on own companies, buyers, and suppliers; optional `influence_type` on party roles (formal approver, committee voter, technical recommender, informal influencer, gatekeeper). Seeded buyers carry accurate `org_type`/`unit_type` where clear (Navy `armed_forces` under MOD; MOS, MOD, MHA ministries; DGDP directorate). Documented in `policies/master-entity-registry.md` (sections 4-5) and `policies/information-science.md` (section 2b), including tender evaluation committees, matrix/committee roles, and principal-agent alignment. `db/neon-schema.sql` is schema version 6. CI checks `parent_org_id` references and cycles.
- **Classification governance:** `registry/taxonomy.yaml` (schema `schemas/taxonomy.schema.json`) holds canonical kebab-case slugs for sectors (8 terms), domains (4), and industries (7), each including the `unclassified` sentinel, with aliases (for example `defence` -> `defense`), optional `broader_term`, status, and Business Ontology metadata. Existing multi-word tags in `registry/buyers.yaml` and `registry/products.yaml` were normalized to kebab-case slugs (old spellings kept as aliases). `policies/information-science.md` section 13 separates routine classification from taxonomy discovery, distinguishes binary, multi-class, and multi-label fields, and defines `classified_by`, `classification_confidence`, and `needs_review`. `evals/README.md` sets task-specific classifier metrics; telemetry has optional `classification_metrics`. CI validates the taxonomy and checks every sector/domain/industry tag against it.
- **Metadata, provenance, and deduplication:** intelligence notes may carry metadata by subtype: descriptive (`language`), structural (`attachments`), administrative (`mime_type`, `page_count`, `content_hash`), provenance (`publisher`, `author`, `dateline`, `article_type`, `source_role`, `canonical_url`), rights (`rights_status`), and lineage (`duplicate_of`, `supersedes_note_id`, `correction_note`). Rules are in `policies/information-science.md` sections 14-15 and `policies/agent-operations.md` section 8; fields are in `templates/intelligence-note.md`. `db/neon-schema.sql` is schema version 7, with CHECK constraints and non-unique lookup indexes (dedup is scoped per own company).
- **Scales, ISO data types, and hybrid search:** `policies/scoring-rubric.md` defines measurement scales (nominal, ordinal, interval, ratio) and allowed operations for scoring criteria and tender/project fields. `policies/information-science.md` section 16 sets ISO 4217 currencies, SI/ISO units, ISO 8601 dates, and time-zone-aware timestamps, with explicit time zones on tender deadlines. `db/neon-schema.sql` is schema version 8 (`opportunities.currency` ISO 4217 CHECK). `policies/agent-operations.md` and `db/README.md` document Reciprocal Rank Fusion (k = 60), language-aware full-text search using `intelligence_notes.language`, and optional deferred chunking (`intelligence_note_chunks`).
- **Knowledge Management, thesaurus standards, and glossaries:** `templates/lessons-learned.md` (`LL-<YEAR>-<SEQ>`) supports post-tender and post-project reviews; `policies/information-science.md` section 17 covers tacit vs explicit knowledge, mandatory capture at tender/project close, pre-departure handover when a role ends, and knowledge protection by confidentiality tier. Close-out steps are required in `templates/project-delivery.md`, `registers/projects/README.md`, and `policies/intake-workflow.md`. The taxonomy adds ISO 25964-style `scope_note` (SN), `related_terms` (RT), and `replaced_by`, with aliases documented as UF and a single-parent `broader_term` hierarchy; CI enforces `replaced_by` rules for deprecated terms. Glossaries: section 19 (core hub terms) and `knowledge/domains/bangladesh-maritime-gov.md` (pack terms).
- **Relations, granularity, and content lifecycle:** `registry/relations.yaml` (schema `schemas/relation.schema.json`) is the controlled vocabulary of 15 predicates for `entity_edges` semantic triples; agents must use only approved predicates and propose new ones via PR. CI validates the vocabulary (12 checks). `policies/master-entity-registry.md` section 6 sets granularity (split vs merge) rules, with an optional `lots` list in `templates/opportunity.md`. `policies/information-science.md` sections 20-22 cover the relation vocabulary, granularity cross-reference, and content lifecycle (`content_state`: draft, reviewed, active, superseded, archived) with a minimum discoverability checklist; `templates/intelligence-note.md` adds optional `content_state` and `steward`.
- **Cascading classifiers, hierarchical classification, and learning loop:** `policies/agent-operations.md` section 10 defines Stage 0 deterministic rules, Stage 1 fast model, Stage 2 strong model, a recall guard, and deductive consistency rules; telemetry has optional `cascade_metrics`. `policies/information-science.md` section 13.5 sets top-down hierarchical classification, and `evals/README.md` adds a hierarchical partial-credit metric. New `policies/learning-loop.md` defines the quarterly learning loop (inputs, single-loop and double-loop learning, governance), linked from `evals/README.md`, `README.md`, and `AGENTS.md`.
- **Bitemporal history, forecasting, and calibration:** `policies/forecasting-and-calibration.md` defines bitemporal history (valid time vs recorded time, append-only corrections), `scale_level` (`macro`, `meso`, `micro`), live-state views, first-class forecasts (`FCST-YYYY-NNNN`, `templates/forecast.md`, schema `schemas/forecast.schema.json`), and closed-loop shadow-tested recalibration that keeps the `>= 0.95` tender-recall guard and needs an owner-approved PR logged as `DEC-*` (`policy_change`). Schemas `schemas/temporal-event.schema.json` and `schemas/indicator.schema.json`; `db/neon-schema.sql` v9 adds `temporal_events`, `indicators`, `forecasts`, and views `v_current_temporal_events`, `v_latest_indicators`, `v_open_forecasts`. Telemetry has optional `calibration_metrics`. `policies/learning-loop.md` cross-references calibration.
- **Capability & Outcome Registry:** new `catalog/capabilities.yaml` (schema `schemas/capabilities.schema.json`) lists 23 components: AI agents `agent-grok`, `agent-claude`, `agent-gemini`; personas; skills (`skill-intake-opportunity` active, four planned); platforms, applications, connectors, and tools. It also defines 7 end-to-end `outcome_routes`: `overnight-email-sync`, `tender-intake-and-shortlist`, `knowledge-gap-research`, `opportunity-fit-scoring`, `multi-scale-forecasting`, `win-to-delivery-handoff`, `forecast-calibration-and-learning`. `scripts/validate.py` adds check 13 (schema, unique IDs, references, `ref_path` existence, staleness warning). `catalog/connectors-skills.md` names the registry as the machine-readable source of truth and marks Linear and HubSpot connected.
- **Audit fixes:** aligned field names and enums across templates, registers, schemas, telemetry, and SQL; fixed the README repository tree; removed leftover database-choice wording; scoped subscription candidates to the starter domain pack. History is in `state/handoff-log.md`.

## Confirmed decisions

| Decision | Choice | Date |
|---|---|---|
| Primary structured database | Neon (Serverless Postgres + pgvector); provisioning deferred until the owner is ready. Storage layer stays interoperable in principle. | 2026-12-24 |
| Repository | `org-intelligence-hub` (private) | 2026-12-24 |
| Initial focus domains (starter domain pack `bd-maritime-gov`) | Bangladesh Navy / Maritime; Bangladesh Government Ministries & Agencies; Defense, Radar & Security Equipment | 2026-12-24 |
| Architecture direction | Multi-dimensional, modular, hybrid, interoperable, generic/neutral: multiple own companies, countries, sectors, domains, industries | 2026-12-24 |
| Change workflow | Branch + pull request for every change after bootstrap; no direct pushes to `main` | 2026-12-24 |

## Seeded registry entries

- Buyers: `ENT-BUY-BD-NAVY`, `ENT-BUY-BD-BCG`, `ENT-BUY-BD-MOS`, `ENT-BUY-BD-MOD`, `ENT-BUY-BD-MHA`, `ENT-BUY-BD-DGDP`
- Products: `PRD-MAR-COASTAL-RADAR`, `PRD-MAR-VTS`, `PRD-SEC-BORDER-SURV`, `PRD-DEF-COMMS`
- Own companies: none (schema only)
- Suppliers: none (schema only; add only verified suppliers)
- Projects: none

## Active work

- None in progress.

## Open questions / next decisions

1. List our operating companies for `registry/companies.yaml` (`OWN-*`), and which domain packs each company uses.
2. Later: provision the Neon project and apply `db/neon-schema.sql` following `db/README.md`; store the connection string as the `DB_PRIMARY_URL` secret (never in this repo).
3. Define which employee Microsoft 365 mailboxes participate in automated project email sync.
4. Confirm the AI CEO advisor's top 3 strategic priorities and risk boundaries for `personas/ceo-advisor.md`.
5. Confirm or adjust the provisional scoring weights in `policies/scoring-rubric.md`.
6. Choose initial overnight subscription sources (official procurement portals and buyer websites) for `catalog/subscriptions.yaml`.
7. Decide whether and when to deploy an MCP server (e.g., Cloudflare Worker) exposing Resources, Prompts, and Tools.
8. Optional, later: upgrade to GitHub Pro (or a paid organization) to turn on hard branch protection and required CODEOWNERS review for `main`.

## Next steps

- Owner reviews this baseline and the open questions above.
- After Neon is connected, load registry seed data into `own_companies`, `entities`, and `entity_aliases` (optional; YAML remains the human-readable source until sync is defined).
