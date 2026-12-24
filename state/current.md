# Current State

Last updated: 2026-12-24 (Asia/Dhaka)
Updated by: Grok (tool portability and adapters)
Paper definition version: v0.3

This file is a lean live snapshot. History lives in `state/handoff-log.md` and the Git log.

## Summary

`org-intelligence-hub` (private) is the model-agnostic policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3): multi-company, multi-country, multi-sector, domain-neutral. No business records (own companies, opportunities, suppliers, projects, decisions, forecasts) exist yet.

## Where things are

- Startup contract: `AGENTS.md`; universal boot prompt: `prompts/bootstrap.md`.
- Frameworks: `frameworks/` (ecosystem-only context, intake, retrieval, analysis, output contracts; on-demand platform assessment).
- Policies: `policies/`. Registry: `registry/`. Registers: `registers/` (including `registers/forecasts/` for pre-Neon `FCST-*`).
- Database: `db/neon-schema.sql` (schema v12), `db/README.md`. Neon Postgres 17.12 is live (project `dawn-paper-29377443`, SQL v12 applied).
- Source-of-truth authority: `catalog/storage-routing.yaml` (`source_of_truth`) and `frameworks/context-and-memory.md` section 5.

## Confirmed decisions

| Decision | Choice | Date |
|---|---|---|
| Primary structured database | Neon (Serverless Postgres + pgvector); live, SQL v12 applied | 2026-12-24 |
| Source of truth | Git for policies, registries, and registers; Neon for intelligence notes corpus, temporal events, indicators, telemetry | 2026-12-24 |
| Change workflow | Branch + pull request for every change; no direct pushes to `main` | 2026-12-24 |
| Context | Ecosystem-only; no reliance on assistant memory or chat history | 2026-12-24 |

## Seeded registry entries

- Buyers: `ENT-BUY-BD-NAVY`, `ENT-BUY-BD-BCG`, `ENT-BUY-BD-MOS`, `ENT-BUY-BD-MOD`, `ENT-BUY-BD-MHA`, `ENT-BUY-BD-DGDP`
- Products: `PRD-MAR-COASTAL-RADAR`, `PRD-MAR-VTS`, `PRD-SEC-BORDER-SURV`, `PRD-DEF-COMMS`
- Own companies, suppliers, projects: none

## Recent changes

- Unified integration blueprint merged into `main` (PR #21).
- Visual design framework, diagrams, and ontology upgrades merged into `main` (PR #22).
- Workspace layout and eval upgrades merged into `main` (PR #23).
- Human-AI orchestration and dashboard merged into `main` (PR #24).
- Tool portability and adapters prepared on branch `architecture/tool-portability-and-adapters` (not yet merged): on-demand `policies/tool-portability.md`, `catalog/port-adapters.yaml` switchboard, `skills/swap-tool/`, validator check #16.

## Active work

- Branch `architecture/tool-portability-and-adapters` awaiting owner review. Initial platform assessment queue complete (8 assessments).

## Open questions / next decisions

1. List our operating companies for `registry/companies.yaml` (`OWN-*`) and their domain packs.
2. Neon is live with SQL v12; confirm `DB_PRIMARY_URL` is stored only as a secret (never in this repo) and decide when to sync registers.
3. Define which Microsoft 365 mailboxes participate in automated email sync.
4. Confirm the AI CEO advisor's top 3 priorities and risk boundaries (`personas/ceo-advisor.md`).
5. Confirm or adjust the provisional scoring weights (`policies/scoring-rubric.md`).
6. Choose initial overnight subscription sources (`catalog/subscriptions.yaml`).
7. Decide whether and when to deploy an MCP server.
8. Optional: GitHub Pro for hard branch protection on `main`.

## Next steps

- Owner reviews `architecture/tool-portability-and-adapters` and the open questions above.
