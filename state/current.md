# Current State

Last updated: 2026-12-24 (Asia/Dhaka)
Updated by: Grok (repository scaffold)
Paper definition version: v0.3

## Summary

The private repository `org-intelligence-hub` has been scaffolded from Paper Definition v0.3. It contains the policy, registry, catalog, template, database schema, telemetry, and evaluation structure. No business records (opportunities, suppliers, projects, decisions, intelligence notes) exist yet.

## Confirmed decisions

| Decision | Choice | Date |
|---|---|---|
| Primary structured database | Neon (Serverless Postgres + pgvector) | 2026-12-24 |
| Repository | `org-intelligence-hub` (private) | 2026-12-24 |
| Initial focus domains | Bangladesh Navy / Maritime; Bangladesh Government Ministries & Agencies; Defense, Radar & Security Equipment | 2026-12-24 |

## Seeded registry entries

- Buyers: `ENT-BUY-BD-NAVY`, `ENT-BUY-BD-BCG`, `ENT-BUY-BD-MOS`, `ENT-BUY-BD-MOD`, `ENT-BUY-BD-MHA`, `ENT-BUY-BD-DGDP`
- Products: `PRD-MAR-COASTAL-RADAR`, `PRD-MAR-VTS`, `PRD-SEC-BORDER-SURV`, `PRD-DEF-COMMS`
- Suppliers: none (schema only; add only verified suppliers)
- Projects: none

## Active work

- None in progress.

## Open questions / next decisions

1. Provision the Neon project and apply `db/neon-schema.sql`; store the connection string as the `DB_PRIMARY_URL` secret (never in this repo).
2. Define which employee Microsoft 365 mailboxes participate in automated project email sync.
3. Confirm the AI CEO advisor's top 3 strategic priorities and risk boundaries for `personas/ceo-advisor.md`.
4. Confirm or adjust the provisional scoring weights in `policies/scoring-rubric.md`.
5. Choose initial overnight subscription sources (official tender portals, ministry sites) for `catalog/subscriptions.yaml`.
6. Decide whether and when to deploy an MCP server (e.g., Cloudflare Worker) exposing Resources, Prompts, and Tools.

## Next steps

- Owner reviews the scaffold and open questions above.
- After Neon is connected, load registry seed data into `entities` / `entity_aliases` (optional; YAML remains the human-readable source until sync is defined).
