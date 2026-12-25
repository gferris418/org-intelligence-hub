# Current State

Last updated: 2026-12-25 (Asia/Dhaka)
Updated by: ChatGPT (PHA-83 Render standby registration)
Paper definition version: v0.3

This file is a lean live snapshot. History lives in `state/handoff-log.md` and the Git log.

## Summary

`org-intelligence-hub` (private) is the model-agnostic policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3): multi-company, multi-country, multi-sector, domain-neutral. Two own-company identities are recorded in the canonical registry; no opportunities, suppliers, projects, decisions or forecasts exist yet.

## Where things are

- Startup contract: `AGENTS.md`; universal boot prompt: `prompts/bootstrap.md`.
- Frameworks: `frameworks/` (ecosystem-only context, intake, retrieval, analysis, output contracts; on-demand platform assessment).
- Policies: `policies/`. Registry: `registry/`. Registers: `registers/` (including `registers/forecasts/`, the Git home for `FCST-*`).
- Database: `db/neon-schema.sql` (schema v15 in the repository, not deployed), `db/README.md`. Neon Postgres 17.12 production metadata independently observed (consistent with v13, 8 forced-RLS tables, no v15 mappings); v15 validated on isolated branch, not deployed to production.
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
- Own companies: `OWN-BD-ACCESS-ASIA`, `OWN-AE-ACCESS-ASIA-MENA` (owner-confirmed onboarding; current standing unverified). Suppliers and projects: none.

## Recent changes

- International classification standards and HS 2022 codes merged into `main` (PR #26).
- Security hardening: authenticated tenant scope and audit remediation merged into `main` (PR #27).
- Single-owner multi-company operating model adopted (PR #28).
- Platform-managed single-owner access made authoritative (PR #29).
- Missing audit safeguards and migration tests reconciled (PR #30, `b240d9a`).
- Architecture and operational readiness evidence consolidated (PR #31, `1c003fd`).
- CI actions pinned and incremental AI runtime roadmap added (PR #32, `b2a4453`).
- P0 documentation cleanup merged (PR #33); two own-company records merged (PR #34), with SQL status compatibility flagged for follow-up.
- PHA-55 owner-consolidated RLS and company status compatibility merged (PR #35, `3b40fe8`).
- Flexible M:N `datastore_topology` added to `catalog/storage-routing.yaml` on branch `architecture/flexible-datastore-topology` (merged via PR #36, `84a644c`).
- Earlier changes (PRs #1–#25) are recorded in `state/handoff-log.md`.

## Active work

- P0 documentation and state cleanup merged via PR #33; post-merge Validate repository succeeded at `ad3fa47`.
- PHA-68: initial company registry entries merged in PR #34; operating status unknown, enrichment and seeded buyer/product verification still pending (Linear auto-marked Done on merge; broader onboarding acceptance remains open).
- PHA-55: owner-wide native-login RLS and database status compatibility merged in PR #35 (`3b40fe8`). Live v15 deployment is not authorized.
- PHA-60: topology safety review and offline validator merged in PRs #36–37; CI passed per owner report. Runtime gateway not implemented.
- Flexible M:N topology and offline validator merged via PRs #36–37.
- PRs #27–48 merged. Platform-managed single-owner access is authoritative. Production v15 deployment is not authorized; isolated rehearsal verified. Initial platform assessment queue complete (8 assessments).
- Branch check (2026-12-25): `policy/cascade-hierarchy-learning` (`d9000d7`) is already merged into `main` via PR #11. Of the 33 non-`main` branches, 32 tips are in `main` history; `fix/audit-hardening` (`7a577b9`) holds only post-merge commits recovered by PR #30 or superseded by PRs #28–#29.

- PHA-69: owner confirmed native GitHub integration and repository keys. Isolated Neon v15 migration and representative actual-login RLS tests passed; classification count preserved (7,727). PR #38 merged at bb7f003; post-merge CI passed (51678305877). PR #39 fixes false-green non-main dispatch; merged and post-merge CI passed. Actual main-only connectivity verified in Actions run 51684502239 (success, connectivity step executed). PHA-70 tracks separately approved production cutover, backup/restore rehearsal and least-privilege client grant plan. No production writes; production company table empty.
- PHA-70: manual production recovery snapshot `snap-blue-hat-bix95ttn` restored into isolated `br-rough-hill-bifxt7jk`. Empty schema diff, exact counts across all 17 public tables, classification checksum parity (7,727 rows). All observed production login roles have BYPASSRLS; proposed non-bypass owner read access and separately approved two-company seed documented in db/README.md. Production cutover, seed, client grants, and fresh recovery point verification remain gated.

- PHA-71: additive serial UIDs merged in PR #43 at `a168595`; PR CI 51686394790 and post-merge CI 51686510251 passed. All 688 allocations and native IDs preserved. PHA-72 merged PR #44 at `8ad5231`; PR CI 51687128809 and post-merge CI 51687272790 passed. PHA-73 first slice merged PR #45 at `8020ebc`; PR CI 51687685337 and post-merge CI 51688664568 passed. All 723 UIDs (35 workflow steps) preserved. PHA-75 PR #46 merged at `1452344`; PR CI 51689418297 and post-merge CI 51689682414 passed. PHA-76 merged PR #47 at `1bf98ed`; PR CI 51690257129 and post-merge CI 51690359410 passed (737 UIDs). PHA-77 merged PR #48 at `5462a04`; PR CI 51691891293 and post-merge CI 51692064856 passed; 741 UIDs. Codex P2 review finding on probe isolation remained unresolved at merge. PHA-78 corrects it and introduces isolated core/semantic dependency audit and SBOM evidence; RED CI 51692277752 exposed missing independent child probe. Latest CI/review pending. Canonical JSON Schema retained. No actual business records created. Remaining nested coverage and PHA-74 external adapters/graph retrieval remain open. No production keys or permissions changed.

## Open questions / next decisions

1. Enrich the two own-company entries when updated evidence arrives; verify current standing, activities, ownership and operating territories before activating domain packs. Verify seeded buyers and products next.
2. Owner manages Neon credentials natively; never store credentials in Git. Decide when to sync registers and deploy v15 after compatibility verification and explicit owner approval.
3. Define which Microsoft 365 mailboxes participate in automated email sync.
4. Confirm the AI CEO advisor's top 3 priorities and risk boundaries (`personas/ceo-advisor.md`).
5. Confirm or adjust the provisional scoring weights (`policies/scoring-rubric.md`).
6. Choose initial overnight subscription sources (`catalog/subscriptions.yaml`).
7. Decide whether and when to deploy an MCP server.
8. Optional: GitHub Pro for hard branch protection on `main`.

## Next steps

- Freeze new policy, framework, persona, and assessment docs until real business work exposes a concrete gap.
- Verify the 6 seeded buyers and 4 products; run 3–5 real `OPP-*` pursuits end-to-end before implementing `runtime/*` (PHA-63–67), custom sync (PHA-57), or approval gateway (PHA-58).
- After PR review and green CI, owner may merge; Grok performs post-merge review. Maintain matching Linear issue and append-only handoff. See `catalog/operational-readiness.md`.

## PHA-79 — enterprise standards expansion (proposed)

Owner requested corporate, business, enterprise and industry standards coverage. Branch policy/pha-79-enterprise-standards extends the existing PHA-75 register with a classified reference matrix, applicability gates, issuer links and open-source candidate tools. No canonical IDs, taxonomy slugs, deployed controls, dependencies or production data changed. Exact edition/licence verification, machine-readable STD records with allocator coverage, controls/evidence mapping and pilot against real work remain tracked in PHA-79. Local validation unavailable in this connector session; PR CI and owner review required. No claim of compliance or certification.

## PHA-80 — initial catalogue proposal

PR #50 merged at a0917aa; pre/post-merge CI passed. PHA-80 proposes 12 edition-specific references, seven screening profiles, schema and cross-reference validation, 26 additional proposed serial allocations, and CI integration. Focused local fixture tests: RED eight failures, GREEN nine passes; full checkout/allocator validation pending GitHub CI. No standards activated, taxonomy replaced, production writes, new dependencies or certification claims. Remaining work: wider verified inventory, issuer rights/amendments, actual applicability and controls/evidence, lifecycle and business workflow pilot.

## PHA-82 — free-first single-owner development proposal

PR #51 merged at 2a780e3. Owner directed free/current-tier platform routing, native platform authentication and proportionate assurance. Proposed capability routing for all eleven ports plus runtime sub-capabilities, no paid activation or new service. Core checks remain mandatory; SQL and semantic suites run for relevant changes or manual dispatch; dependency audit remains strict on explicit dispatch, not routine CI. Private development PRs and main pushes retain core validation. Existing RLS, credential pointers, confidentiality, approvals and production gates preserved. Workflow validation and owner review pending. No production writes, credential changes or service provisioning.

PHA-82 local disposable Git fixture: six scope-selection scenarios passed (documentation, SQL, semantic, workflow, unknown baseline, manual dispatch). Reconciled stale Neon platform catalogue provisioning status with recorded main-only connectivity; no new service enabled. Full repository CI pending.

## PHA-83 — Render standby runtime proposal

PR #52 merged at f0aac56. Owner confirmed Render My Workspace; read-only inventory showed no services, databases, Key Value instances or projects. Proposed PLAT-RENDER with UID OIH-0000000768-PLT-GLB-PLAT-RENDER and render_free under PORT-COMPUTE standby adapters; existing active routes and 767 prior identifiers unchanged. Published Free limits checked on 2026-12-25; actual billing/remaining quotas unverified. No deployed runtime, new resource, secret, payment, production write or public exposure. Prepare free-plan deployment only for an actual scoped HTTP requirement. Canonical allocator/CI verification and owner review pending.
