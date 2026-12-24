# Current State

Last updated: 2026-12-25 02:36 (Asia/Dhaka)
Updated by: Grok (P0 documentation/state cleanup + assistant workflow handoff, branch `ops/p0-doc-and-state-cleanup`)
Paper definition version: v0.3

This file is a lean live snapshot. History lives in `state/handoff-log.md` and the Git log.

## Summary

`org-intelligence-hub` (private) is the model-agnostic policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3): multi-company, multi-country, multi-sector, domain-neutral. No business records (own companies, opportunities, suppliers, projects, decisions, forecasts) exist yet.

## Where things are

- Startup contract: `AGENTS.md`; universal boot prompt: `prompts/bootstrap.md`.
- Frameworks: `frameworks/` (ecosystem-only context, intake, retrieval, analysis, output contracts; on-demand platform assessment).
- Policies: `policies/`. Registry: `registry/`. Registers: `registers/` (including `registers/forecasts/`, the Git home for `FCST-*`).
- Database: `db/neon-schema.sql` (schema v14 in repository; deployment pending), `db/README.md`. Neon Postgres 17.12 and SQL v13 deployment are owner-reported; v14 repository migration validated, deployment not confirmed.
- Source-of-truth authority: `catalog/storage-routing.yaml` (`source_of_truth`) and `frameworks/context-and-memory.md` section 5.

## Confirmed decisions

| Decision | Choice | Date |
|---|---|---|
| Primary structured database | Neon (Serverless Postgres + pgvector); owner-reported v13 deployment | 2026-12-24 |
| Source of truth | Git for policies, registries, and registers; Neon for intelligence notes corpus, temporal events, indicators, telemetry | 2026-12-24 |
| Change workflow | Branch + pull request for every change; no direct pushes to `main` | 2026-12-24 |
| Context | Ecosystem-only; no reliance on assistant memory or chat history | 2026-12-24 |
| Assistant division of labor | ChatGPT and other AI assistants execute development work; Grok performs post-merge review after every PR merge (to conserve Grok usage) | 2026-12-25 |

## Seeded registry entries

- Buyers: `ENT-BUY-BD-NAVY`, `ENT-BUY-BD-BCG`, `ENT-BUY-BD-MOS`, `ENT-BUY-BD-MOD`, `ENT-BUY-BD-MHA`, `ENT-BUY-BD-DGDP`
- Products: `PRD-MAR-COASTAL-RADAR`, `PRD-MAR-VTS`, `PRD-SEC-BORDER-SURV`, `PRD-DEF-COMMS`
- Own companies, suppliers, projects: none

## Recent changes

- International classification standards and HS 2022 codes merged into `main` (PR #26).
- Security hardening: authenticated tenant scope and audit remediation merged into `main` (PR #27).
- Single-owner multi-company operating model adopted (PR #28).
- Platform-managed single-owner access made authoritative (PR #29).
- Missing audit safeguards and migration tests reconciled (PR #30, `b240d9a`).
- Architecture and operational readiness evidence consolidated (PR #31, `1c003fd`).
- CI actions pinned and incremental AI runtime roadmap added (PR #32, `b2a4453`).
- Earlier changes (PRs #1–#25) are recorded in `state/handoff-log.md`.

## Active work

- P0 documentation and state cleanup prepared on branch `ops/p0-doc-and-state-cleanup` for owner review (schema v13/v14 wording, stale Neon wording, handoff log, README layout, single-owner paragraph deduplication, and assistant division of labor). Not merged.
- Linear project `P-PHA-3` labeled (`audit`, `runtime`, `onboarding`, `needs-owner-decision`) and `PHA-51`, `PHA-52`, `PHA-54`, `PHA-55`, `PHA-56` moved to `In Review` pending acceptance evidence.
- PRs #27–32 merged; `main` is at `b2a4453` (PR #32). Platform-managed single-owner access is authoritative. Live database v14 deployment is not authorized or verified. Initial platform assessment queue complete (8 assessments).
- Branch check (2026-12-25): `policy/cascade-hierarchy-learning` (`d9000d7`) is already merged into `main` via PR #11. All 33 non-`main` branches are merged or superseded; owner will delete them later.

## Open questions / next decisions

1. List our operating companies for `registry/companies.yaml` (`OWN-*`) and their domain packs.
2. Owner manages Neon credentials natively; never store credentials in Git. Resolve the v14 single-company-per-login RLS caveat (`db/migrations/014-authenticated-tenant-scope.sql`) before deciding when to deploy v14 and sync registers.
3. Define which Microsoft 365 mailboxes participate in automated email sync.
4. Confirm the AI CEO advisor's top 3 priorities and risk boundaries (`personas/ceo-advisor.md`).
5. Confirm or adjust the provisional scoring weights (`policies/scoring-rubric.md`).
6. Choose initial overnight subscription sources (`catalog/subscriptions.yaml`).
7. Decide whether and when to deploy an MCP server.
8. Optional: GitHub Pro for hard branch protection on `main`.

## Next steps

- Freeze new policy, framework, persona, and assessment docs until real business work exposes a concrete gap.
- Onboard operating companies into `registry/companies.yaml` (`OWN-*`), verify the 6 seeded buyers and 4 products, and run 3–5 real opportunities (`OPP-*`) end-to-end before building `runtime/*` (`PHA-63`–`PHA-67`), the custom sync engine (`PHA-57`), or the approval gateway (`PHA-58`).
- Every PR must update `state/current.md`, append to `state/handoff-log.md`, and update matching Linear issues (`P-PHA-3`); Grok reviews after each merge to `main`. See `catalog/operational-readiness.md`.
