# Current State

Last updated: 2026-12-24 (Asia/Dhaka)
Updated by: Grok (agent + human collaboration governance update)
Paper definition version: v0.3

## Summary

The private repository `org-intelligence-hub` has been scaffolded from Paper Definition v0.3. It contains the policy, registry, catalog, template, database schema, telemetry, and evaluation structure. No business records (opportunities, suppliers, projects, decisions, intelligence notes) exist yet.

## Architecture update (2026-12-24)

- Core made multi-company, multi-country, multi-sector, and domain-neutral. Dimension tags on records: `own_company_id`, `country_code`, `sector`, `domain`, `industry`.
- `registry/companies.yaml` added for our own operating companies (`OWN-*`); empty until the owner lists companies.
- Business Ontology metadata (`version`, `steward`, `source_of_record`, `verified_at`) added to registry entries; Decision Ontology fields added to decisions (`templates/decision.md`).
- Bangladesh maritime/government/defense scope is framed as the starter domain pack (`knowledge/domains/bangladesh-maritime-gov.md`).
- Added `db/README.md` (Neon guidelines), `policies/agent-operations.md`, and `skills/README.md`.

## Collaboration governance update (2026-12-24)

- Added universal agent entrypoint `AGENTS.md`, with `CLAUDE.md` and `GEMINI.md` as thin pointers to it.
- Moved the intake skill to the open Agent Skills layout: `skills/intake-opportunity/SKILL.md` (frontmatter `name`, `description`). The old flat `skills/intake-opportunity.md` is removed.
- Added `CONTRIBUTING.md`, `.github/CODEOWNERS`, and `.github/pull_request_template.md` for human + agent collaboration via branches and pull requests.
- Added formal JSON Schemas in `schemas/` (`company`, `entity`, `decision`) and extended CI to check governance files, skills layout, schemas, and registry/decision validation.
- Process note: agents should use branches + PRs for parallel work; direct pushes to `main` so far were single-agent setup commits made at the owner's request.

## Confirmed decisions

| Decision | Choice | Date |
|---|---|---|
| Primary structured database | Neon (Serverless Postgres + pgvector) | 2026-12-24 |
| Repository | `org-intelligence-hub` (private) | 2026-12-24 |
| Initial focus domains (starter domain pack) | Bangladesh Navy / Maritime; Bangladesh Government Ministries & Agencies; Defense, Radar & Security Equipment | 2026-12-24 |
| Architecture direction | Multi-dimensional, modular, hybrid, interoperable, generic/neutral: multiple own companies, countries, sectors, domains, industries | 2026-12-24 |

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
6. Choose initial overnight subscription sources (official tender portals, ministry sites) for `catalog/subscriptions.yaml`.
7. Decide whether and when to deploy an MCP server (e.g., Cloudflare Worker) exposing Resources, Prompts, and Tools.

## Next steps

- Owner reviews the scaffold and open questions above.
- After Neon is connected, load registry seed data into `entities` / `entity_aliases` (optional; YAML remains the human-readable source until sync is defined).
