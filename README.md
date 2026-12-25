# org-intelligence-hub

## Single-owner operating model

The canonical statement of the single-owner operating model is in [policies/security-approvals.md](policies/security-approvals.md#single-owner-operating-model).

Model-agnostic AI intelligence, canonical entity registry, and opportunity management policy hub.

This repository is the **policy and context hub** for the AI Intelligence & Opportunity System (Paper Definition v0.3, extended for multi-company and domain-neutral operation). It holds guidelines, schemas, canonical IDs, scoring rubrics, personas, skills, and human-readable shared state. AI assistants (Grok, Gemini, Claude, and others) and workflow automations **execute against these rules**; the repo itself is not an execution monolith. Updating one policy here updates every agent without redeploying code.

The core is **multi-company, multi-country, multi-sector, and domain-neutral**. Country-, sector-, and domain-specific knowledge lives in pluggable packs under `knowledge/domains/`.

Primary structured database: **Neon (Serverless Postgres + pgvector)**, chosen by the owner. Repository schema is v15 (`db/neon-schema.sql`) on `main` @ `621c7a1`. Live Neon production is independently verified at schema v15 on Postgres 17.12 as of 2026-12-25 03:54 UTC / 09:54 UTC+6. Keep those two records separate (PHA-56 / AUD006). See `db/README.md` and `db/neon-schema.sql`. The storage layer stays interoperable in principle: routing lives in `catalog/storage-routing.yaml`, and records are plain Markdown/YAML/SQL.

---

New here? Agents start with [`AGENTS.md`](AGENTS.md); humans and agents contributing changes follow [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Agent startup read order

Any connected AI assistant starts a session by reading, in this order (or by following the universal boot prompt in `prompts/bootstrap.md`):

0. `AGENTS.md`, then `frameworks/context-and-memory.md` — ecosystem-only context; never rely on private assistant memory or chat history.

1. `state/current.md` — active work, recent decisions, open questions.
2. `policies/security-approvals.md` — what you may do automatically vs. what needs human approval.
   - Workspace layout (on-demand): `policies/workspace-layout.md` — where Git/Obsidian/Graphify, SharePoint, Neon, and Linear files live, and the SharePoint folder blueprint.
   - Tool portability (on-demand): `policies/tool-portability.md` — ports-and-adapters design so any tool can be replaced; adapter switchboard `catalog/port-adapters.yaml`; swap procedure `skills/swap-tool/SKILL.md`.
   - International classifications (on-demand): `catalog/classifications/standards-registry.yaml`, with ISIC Rev. 4 and WCO HS 2022 spines; full reference tables in Neon (`db/README.md`; tables introduced in schema v13, live production now schema v15).
   - Human-AI orchestration (on-demand): `policies/human-ai-orchestration.md` — actor types, execution modes, and the Managing Director → AI-CEO → actor loop.
   - Personas index (on-demand): `personas/README.md`. Onboarding skill: `skills/onboard-employee/SKILL.md`. Workforce evaluation (on-demand): `frameworks/workforce-evaluation.md`.
3. `policies/agent-operations.md` — model routing, context trimming, reranking, and output guardrails.
4. `catalog/storage-routing.yaml` — where each data class lives (GitHub, Neon, M365, local desktop) and the **credential pointer** (never a raw secret).
5. `catalog/connectors-skills.md` — which tools and skills you may use, and for what.
   - Also check `catalog/platform-capabilities.yaml` before proposing new tools or using platform features: use Free/Current-tier capabilities first.
   - See `catalog/platform-integrations.yaml` for cross-platform integrations available on the free/current tier.
   - See `diagrams/README.md` (on-demand) for the diagram index, and `frameworks/visual-design.md` (on-demand) for visual design rules.
   - See `catalog/integration-blueprint.md` (on-demand) for the typed integration graph: agent-to-platform and platform-to-platform edges, action owners, and loop guards.
6. The persona file for the role you were asked to play (`personas/`).
7. The skill for the task (`skills/`, see `skills/README.md`), plus `registry/` files needed to resolve entities and people to canonical IDs (`PER-*` in `registry/people.yaml`, roles in `registry/party-roles.yaml`).
8. Only the `knowledge/domains/` packs matching the active `own_company_id`, `country_code`, and `domain` slice; check internal knowledge before going to the web.

If a file you need does not exist or is empty, say so and ask. Do not fill gaps from generic model memory and present them as system facts.

## Shutdown / handoff protocol

Before ending a session (or switching to another assistant):

1. Update `state/current.md`: what was done, decisions made, open questions, next steps, and who/what is blocked.
2. Append one entry to `state/handoff-log.md` (date/time with time zone, assistant name, summary, files touched).
3. Record bid/no-bid or other business decisions in `registers/decisions/` using `templates/decision.md`.
4. At tender or project close, capture lessons learned using `templates/lessons-learned.md` (see `policies/information-science.md`, section 17).
5. Leave no raw secrets, tokens, or credentials in any file. Use pointers only (see `catalog/storage-routing.yaml`).
6. Put changes on a branch and open a pull request into `main` with a clear message (see `CONTRIBUTING.md`); do not push directly to `main`. Changes to policies, registry IDs, or approval rules must be reviewable by the owner.

## Core principles

- **Policy hub, not execution monolith.** Rules live here; agents and automations execute them.
- **Multi-dimensional and domain-neutral.** Every record carries `own_company_id`, `country_code`, `sector`, `domain`, and `industry` tags, so the same core works for multiple operating companies, countries, sectors, domains, and industries.
- **Modular.** Knowledge is organized as pluggable domain packs; skills are small and grouped by lifecycle stage.
- **Hybrid and interoperable.** Cloud, Microsoft 365, and local storage coexist; plain Markdown, YAML, JSON, and SQL keep the hub usable by any assistant or tool.
- **Self-contained agent enablement.** `knowledge/`, `skills/`, `policies/`, and `registry/` give agents the domain knowledge and procedures they need so they do not drift or rely on model memory.
- **Model-agnostic continuity.** `state/current.md` lets work resume cleanly across Grok, Gemini, and Claude.
- **Two ontologies.** The **Business Ontology** (`registry/`, `entities`) says what exists; the **Decision Ontology** (`registers/decisions/`) says what was decided, about which object, by whom, on what evidence, and until when.
- **Information science discipline.** Every email, tender, product note, and web update is classified by domain, industry, sector, and format, stored as readable Markdown alongside structured records.
- **From data lake to decision engine.** Collection feeds opportunity scoring, demand forecasting, and win/loss feedback loops.
- **Lean Data Fabric (no rip-and-replace).** `catalog/storage-routing.yaml` and `registry/` connect data where it already lives (M365 SharePoint/Outlook, Linear, Neon, local desktop) instead of migrating it into one store.
- **One clean tool per tier.** Microsoft 365 Business Basic plus free tiers on GitHub, Cloudflare, Linear, and Neon; memory and state stay decoupled from any single model.
- **Start as a skill, promote to an agent.** Skills stay under 500 lines and use scripts for fixed steps. Promote to an autonomous agent only when a job needs its own tools, loop, or permissions, and always with a hard turn cap and an independent checker.
- **Hybrid Orchestration + Choreography.** Strict step-by-step orchestration with human-in-the-loop on the critical path (intake, validation, approval, outreach, bid decisions). Async workers (GitHub Actions, Cloudflare Workers, Power Automate) handle indexing, tagging, and notifications.
- **3-tier Trust Stack.** Trust in Information → Trust in Intelligence → Trust in Actions; each tier inherits the one below.
- **External verification.** Validate outside the LLM: deterministic schema checks, reproducible failure replays, data lineage, and real business outcomes (see `evals/README.md`).

## Dimensions

| Tag | Meaning | Example shape |
|---|---|---|
| `own_company_id` | Which of our operating companies the record belongs to (`registry/companies.yaml`) | `OWN-<COUNTRY>-<SLUG>` |
| `country_code` | ISO 3166-1 alpha-2 country | `<CC>` |
| `sector` | Buyer or market segment | canonical slug from `registry/taxonomy.yaml`, or `unclassified` |
| `domain` | Broad subject area | canonical slug from `registry/taxonomy.yaml`, or `unclassified` |
| `industry` | Commercial industry | canonical slug from `registry/taxonomy.yaml`, or `unclassified` |

These tags appear on registry entries, register records, templates, and SQL tables.

**Relation vocabulary:** relationships between objects are semantic triples (subject -> predicate -> object) stored in `entity_edges`. Predicates come only from `registry/relations.yaml` (schema `schemas/relation.schema.json`); agents must not invent predicates and propose new ones through a pull request.

**Classification governance:** `sector`, `domain`, and `industry` use canonical slugs from `registry/taxonomy.yaml` (schema `schemas/taxonomy.schema.json`). Agents never invent unapproved taxonomy slugs during intake; when no approved term fits they use `unclassified` and record the idea in `proposed_tags`. New terms are added only through a reviewed pull request. See `policies/information-science.md`, section 13.

## Two ontologies

**Business Ontology — what exists.** Objects: our companies (`OWN-*`), buyers (`ENT-BUY-*`), suppliers (`ENT-SUP-*`), products (`PRD-*`), opportunities (`OPP-*`), projects (`PRJ-*`). Every object carries:
- a versioned definition (`version`)
- a steward who answers for it (`steward`)
- a source of record (`source_of_record`) and a verified date (`verified_at`)

**Decision Ontology — what was decided.** Decisions, commitments, policies, exceptions, approvals, and outcomes. A decision is **about** an object, **binds** an owner, and **supersedes** an older one. Every decision carries:
- `state`: `proposed`, `active`, or `superseded`
- `owner` and `authority_limit`
- `evidence`, `review_date`, and `expires_at`

Agent test: when asked why something was decided, name the decision, who approved it, on what evidence, and when it expires. See `registers/decisions/README.md`.

## MCP 3-primitive map

The repository is designed to be exposed to any AI host through MCP using three primitives.

| Primitive | What it exposes | Examples in this repo |
|---|---|---|
| **Resources** (read-only context) | Current state, registry, knowledge, policies | `state/current.md`, `registry/*.yaml`, `knowledge/**`, `policies/**`, `catalog/**` |
| **Prompts** (reusable instructions) | Skills, personas, templates | `skills/<slug>/SKILL.md`, `personas/*.md`, `templates/*.md` |
| **Tools** (governed actions) | Writes and external actions, each behind the approval rules in `policies/security-approvals.md` | Create/update `OPP-*` records, query/write Neon, create Linear tasks, draft (not send) email |

A future free Cloudflare Worker MCP server can serve all three to any assistant. Until then, assistants read the files directly.

## Repository layout

```
org-intelligence-hub/
├── README.md                     # This file: startup order, handoff protocol, MCP map, principles
├── AGENTS.md                     # Universal startup contract for any AI agent (single source of truth)
├── CLAUDE.md                     # Pointer to AGENTS.md
├── GEMINI.md                     # Pointer to AGENTS.md
├── CONTRIBUTING.md               # Human + agent collaboration: branches, PRs, handoff log, validation
├── state/
│   ├── current.md                # Human-readable handoff state
│   └── handoff-log.md            # Chronological audit trail across assistants
├── registry/                     # Business Ontology
│   ├── companies.yaml            # Our own operating companies (OWN-*)
│   ├── buyers.yaml               # Canonical buyer/organization IDs + aliases
│   ├── suppliers.yaml            # Canonical vendor/manufacturer IDs + aliases
│   ├── products.yaml             # Canonical product & capability taxonomy
│   ├── projects.yaml             # PRJ-* master index
│   ├── people.yaml               # Canonical person identities (PER-*), Party-Role pattern
│   ├── party-roles.yaml          # Time-bounded role assignments (ROLE-*)
│   ├── taxonomy.yaml             # Controlled vocabularies: sectors, domains, industries
│   └── relations.yaml            # Controlled relation vocabulary (predicates for entity_edges)
├── registers/
│   ├── opportunities/            # OPP-* pursuit records (Markdown + frontmatter)
│   ├── projects/                 # PRJ-* delivery workspaces
│   ├── decisions/                # Decision Ontology: decision & assumption logs
│   └── forecasts/                # FCST-* forecast records (Git home)
├── knowledge/
│   ├── domains/                  # Pluggable country/sector/domain packs (starter: bangladesh-maritime-gov.md)
│   └── patterns/                 # Evaluated analytical & database patterns
├── frameworks/                   # Portable Agent Runtime Kit: context & memory, prompt intake, retrieval, analytical methods, output contracts
├── diagrams/                     # On-demand visuals: flows/ (Mermaid), posters/ (HTML/SVG), charts/ (Vega-Lite); index in diagrams/README.md
├── prompts/
│   └── bootstrap.md              # Universal boot prompt for any AI assistant
├── skills/                       # Agent Skills: skills/<slug>/SKILL.md (see skills/README.md)
├── policies/                     # Information science, intake, scoring, security & approvals, agent operations, master entity registry, learning loop, forecasting & calibration
├── personas/                     # CEO advisor, researcher, project coordinator
├── catalog/                      # Platforms (platform-capabilities.yaml: free/current vs paid tiers; platform-integrations.yaml: cross-platform integrations), connectors/skills, storage routing, subscriptions
│                                 # operational-readiness.md: capability maturity and evidence; ai-runtime-roadmap.md: runtime work packages
├── templates/                    # Opportunity, project delivery, intelligence note, decision, lessons learned, forecast
├── schemas/                      # JSON Schemas for registry files (incl. person, party-role, taxonomy), decision records, and approval gateway records
├── runtime/
│   ├── guardrails/
│   │   └── approval_gateway.py   # Fail-closed approval gateway (PHA-58 / AUD-008)
│   └── evals/                    # Deterministic evaluation replay (PHA-59 / AUD-009)
├── db/
│   ├── README.md                 # Neon provisioning and usage guidelines
│   ├── neon-schema.sql           # Neon Postgres + pgvector schema (v15 in repository)
│   ├── migrations/               # Reviewed migrations (014-authenticated-tenant-scope.sql: v13 -> v15)
│   └── tests/                    # tenant-isolation.sql regression test (run in CI)
├── telemetry/
│   └── schema.json               # Run log format for the 8 lean telemetry metrics
├── evals/
│   ├── README.md                 # External verification & failure replay guide
│   ├── manifest.json             # Per-dimension and overall regression thresholds
│   └── cases/                    # Seeded and executable replay cases
├── .github/
│   ├── CODEOWNERS                # Owner review for governance, policy, company, db, schema paths
│   ├── pull_request_template.md  # PR checklist
│   └── workflows/
│       └── validate.yml          # Manual GitHub Actions fallback for the same validation checks
├── .circleci/
│   └── config.yml                # Routine CI: syntax, schemas, IDs, governance, skills, links, secrets
└── scripts/
    ├── validate.py               # Runs the same validation checks locally
    ├── normalize_source.py       # Canonical URL and content_hash (stdlib)
    ├── score_rubric.py           # Weighted opportunity fit score (stdlib)
    ├── score_forecast.py         # Forecast errors and Reciprocal Rank Fusion (stdlib)
    ├── approval_gateway.py       # CLI wrapper for the approval gateway
    ├── run_evals.py              # Deterministic / opt-in live evaluation runner
    ├── test_helpers.py           # unittest suite for the helper scripts (run in CI)
    ├── test_approval_gateway.py  # unittest suite for the approval gateway (run in CI)
    └── test_evals.py             # unittest suite for the evaluation runner (run in CI)
```

## Canonical ID conventions

| Entity | Format | Example shape |
|---|---|---|
| Own operating company | `OWN-<COUNTRY>-<SLUG>` | `OWN-<COUNTRY>-<SLUG>` |
| Buyer / customer organization | `ENT-BUY-<COUNTRY>-<SLUG>` | `ENT-BUY-<COUNTRY>-<SLUG>` |
| Vendor / Supplier | `ENT-SUP-<COUNTRY>-<SLUG>` | `ENT-SUP-<COUNTRY>-<SLUG>` |
| Product / Capability | `PRD-<DOMAIN>-<SLUG>` | `PRD-<DOMAIN>-<SLUG>` |
| Opportunity | `OPP-<YEAR>-<SEQ>` | `OPP-<YEAR>-001` |
| Project (Won) | `PRJ-<YEAR>-<SEQ>` | `PRJ-<YEAR>-001` |
| Decision | `DEC-<YEAR>-<SEQ>` | `DEC-<YEAR>-001` |
| Person (canonical identity) | `PER-<COUNTRY>-<SLUG>` | `PER-<COUNTRY>-<SLUG>` |
| Party role (time-bounded) | `ROLE-<YEAR>-<SEQ>` | `ROLE-<YEAR>-001` |

`<COUNTRY>` is an ISO 3166-1 alpha-2 code. IDs are immutable once assigned. Names, spellings, abbreviations, and local-language names are stored as aliases.

**Party-Role separation:** people (`registry/people.yaml`, `schemas/person.schema.json`) and organizations keep one immutable identity; the roles they hold are time-bounded assignments in `registry/party-roles.yaml` (`schemas/party-role.schema.json`). See `policies/master-entity-registry.md`.

## Domain packs

Country- and domain-specific scope lives in `knowledge/domains/`, indexed in `knowledge/domains/README.md`. The starter pack is `knowledge/domains/bangladesh-maritime-gov.md`; its seeded buyers and products are in `registry/`, tagged by `country_code` and `domain`.

## Status

As of Dec 25, 2026: PRs #1–#59 are merged into `main` (`1982085`). Repository schema v15 is on `main`. Live Neon production is independently verified at schema v15, with `oih_owner` registered and the two own-company rows seeded (`status='unknown'`). Security reporting is in `SECURITY.md`. CircleCI runs a full-history Gitleaks scan, hash-pinned dependency installs, digest-pinned images, and `pip-audit`. The PHA-58 / AUD-008 approval gateway is on `main`. This branch proposes PHA-59 / AUD-009 executable AI evaluations in CI. No opportunities, suppliers, projects, decisions, or forecasts have been recorded yet. See `state/current.md` for open decisions.

## Governance on GitHub Free (private repository)

`org-intelligence-hub` is a **private repository on GitHub Free**. On this plan, GitHub does **not** enforce branch protection rules, rulesets, or blocking CODEOWNERS reviews for private repositories; that requires GitHub Pro (personal account) or a paid organization plan. `.github/CODEOWNERS` therefore records who should review which paths, but GitHub does not block a merge without that review.

Until then, governance rests on two free layers:
1. **Policy-enforced branch + pull request workflow** for all humans and agents: after the initial bootstrap, never push directly to `main`; work on a branch (`feat/`, `policy/`, `registry/`, `ops/`) and open a pull request (see `CONTRIBUTING.md`).
2. **Automated CircleCI `validate-repository` CI** (`.circleci/config.yml`) on every pull request and every push, including pushes to `main`. GitHub Actions `Validate repository` remains a manual fallback.

**Turning on hard protection later (GitHub Pro or paid org):** in the repository settings, add a branch protection rule or ruleset for `main` that requires a pull request before merging, requires the CircleCI `validate-repository` status check to pass, requires review from Code Owners, and blocks force pushes and deletions. Then update this section.

**Learning loop:** outcomes, evaluations, and lessons learned feed a quarterly review (plus ad-hoc reviews) described in `policies/learning-loop.md`; resulting changes ship as owner-approved pull requests and are logged as `DEC-*` decisions.

**Forecasting and calibration:** bitemporal history, multi-scale indicators, first-class forecasts (`FCST-*`, `templates/forecast.md`), and shadow-tested recalibration are described in `policies/forecasting-and-calibration.md`.

**Capability & Outcome Registry:** `catalog/capabilities.yaml` (schema `schemas/capabilities.schema.json`) is the machine-readable source of truth for what each AI agent, skill, persona, platform, application, connector/plugin, and tool can do, its limits, integrations, approval gates, and fallbacks, and for the end-to-end `outcome_routes`. Human-readable companion: `catalog/connectors-skills.md`.

**360° commercial intelligence:** across public, private, and institutional markets, the hub tracks the full commercial cycle for every operating company and country: upstream pre-solicitation signals and hypotheses (`signal`, `hypothesis`, `pre_solicitation`), formal opportunities, competitors and partnerability, post-award outcomes for won, lost, and no-bid opportunities (`AWD-*`, `opportunity_awards`, `v_upcoming_renewals`), and commercial-performance metrics feeding the learning loop.

**Portable Agent Runtime Kit:** `frameworks/` holds five model-agnostic specs, and `prompts/bootstrap.md` boots any assistant from the repository alone. The rule is zero reliance on vendor assistant memory: durable facts live in the repository, Neon, SharePoint/Microsoft 365, or the secret vault.
