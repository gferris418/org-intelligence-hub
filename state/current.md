# Current State

Last updated: 2026-12-25 (Asia/Dhaka)
Updated by: ChatGPT (PHA-99 / data collection priority)
Paper definition version: v0.3

This is the canonical current operational snapshot. Historical evidence lives in `state/handoff-log.md` and Git history; live task status lives in Linear. The repository revision below is an observed baseline, not a claim about the current HEAD of this file.

## Summary

`org-intelligence-hub` is the private, model-agnostic policy and context hub for the AI Intelligence & Opportunity System: multi-company, multi-country, multi-sector and domain-neutral. Keep identity separate from contextual roles, and distinguish evidence-bearing assertions from classification tags. See `AGENTS.md` for startup.

## Repository evidence

Observed main baseline: `17c3f0c00021702385d23ff7c7371061436cd602` (PR #88 merged). Core, SQL, semantic and AI evaluation checks passed. [Workflow evidence](https://app.circleci.com/workflow/90827103-81a2-4777-adc3-cf875b6f2b23).

- Git contains the role-neutral contextual catalogue, revision-aware role assignments, additive migration 016, deterministic source reconciliation and disposable materialization rehearsal (PRs #72–#75). Legacy identities and existing UIDs are preserved. Actual-source review and owner-approved production cutover remain separate.
- The metadata application profile, ledger-linked intake checks and typed assertions for sector participation, government mandates and appointments are merged (PRs #76–#78). PHA-98 deterministic timestamp repair (PR #79) is merged.
- The identifier ledger contains 1,047 entries at the observed baseline; PHA-89 proposes one additional migration file UID (1,048 total), preserving prior allocations.
- PR #80 restricts the approval gateway to simulation, rejects asymmetric scope and external executors, and labels simulated outcomes. Caller-supplied approvals are not authenticated. No live execution authorization follows from an allow result.
- Deterministic AI replay is implemented in CI; live-model evidence is not implied by an offline pass.

## Live platform state

Previously verified cutover: Neon production schema v15, 2026-12-25 03:54 UTC / 09:54 Asia/Dhaka. Project `dawn-paper-29377443`, branch `br-wandering-silence-bik1qqw3`, database `neondb`, region `aws-ap-southeast-1`, PostgreSQL 17.12. Two own-company seed rows and 7,727 classification rows were recorded at cutover; all other public tables were empty then. See `db/README.md` section 18 for dated evidence.

Read-only catalog reinspection on 2026-12-25 confirmed PostgreSQL 17.12, 12 forced-RLS tables, 12 public policies, four invoker views and five shared tables without RLS. The application owner login has no superuser, bypass-RLS, role-creation or database-creation privilege, no role memberships and no direct CRUD privileges on internal mapping tables. Broad public CRUD remains available to the owner login. Inspection used the administrative connection; actual service-client privilege segregation and scoped access remain unverified (PHA-102). No production writes were made.

A further read-only query confirmed two own-company rows, 7,727 classification records, one registered owner-login mapping and no contextual identity schema. Migration 016 is present in Git but production cutover is not authorized by that fact. Git-to-Neon production synchronization remains disabled pending a separate owner decision. A subsequent read-only information_schema query confirmed 17 public base tables and two oih_security base tables; no oih_context schema or tables (2026-12-25). Migrations 016 and 017 remain unapplied; live company IDs exactly match Git (OWN-BD-ACCESS-ASIA and OWN-AE-ACCESS-ASIA-MENA). Migration 018 proposed. No production writes.

## Where things are

- Startup: `AGENTS.md`, `prompts/bootstrap.md`; frameworks under `frameworks/`.
- Policies and schemas: `policies/`, `schemas/`; canonical registries: `registry/`; registers: `registers/`.
- Domain packs: `knowledge/domains/README.md`; verify government buyer candidates before operational reliance.
- Database: `db/neon-schema.sql`, `db/README.md`, `db/security-remediation.md`.
- Security: `SECURITY.md`; simulation gateway: `runtime/guardrails/approval_gateway.py`, `scripts/approval_gateway.py`.
- AI evaluation: `runtime/evals/`, `scripts/run_evals.py`, `evals/manifest.json`.
- Data authority: `catalog/storage-routing.yaml`, `frameworks/context-and-memory.md` section 5.
- Sync: `catalog/sync-manifest.yaml`, `scripts/sync_git_to_neon.py` (dry-run).

## Confirmed decisions

- Git is authoritative for policies, registries and registers; Neon for the intelligence-notes corpus, temporal events, indicators and telemetry.
- Use owner-reviewed branches and PRs, not direct pushes to main. Enforced branch protection remains to be verified (PHA-53).
- Use ecosystem-only context, native platform access, free/current tiers and explicit approvals; no new paid services or production permission changes without owner approval.
- Identity remains immutable; business roles and classifications are contextual and time-bounded. Production identity cutover requires a separate owner decision.

## Active work and next steps

- Urgent: PHA-86/89 — canonical entity migration, reconciliation, source evidence and owner-approved production cutover.
- Urgent: PHA-99 — public-source assertion persistence and edition-specific classification references. PR #85 merged the first three port authorities, three mandates and four evidence sources. PR #86 merged three edition references, eight selected code records, exact lookup and typed predicates; full reference hierarchies remain outstanding. Migration 017 and deterministic public knowledge export merged in PR #88; disposable SQL parity and competency queries passed. PHA-89 proposes migration 018, a repeatable append-only importer with exact typed reconciliation and operator SQL export.
- Urgent: PHA-95 — full temporal and evidence-grounded competency queries, including canonical post and appointment history; assertion query merged; historical public officeholder query and five sourced appointment terms merged in PR #87; SQL projection merged in PR #88.
- Urgent: PHA-96 — public-source Bangladesh maritime and garments intelligence pilot; first port authority batch merged. PR #86 merged two garments agencies and scoped registration/inspection mandates; PHA-95 merged selected historical Home Affairs ministerial terms. Port positions and broader agency coverage remain next.
- Deferred at owner direction: PHA-100/53/102/103 additional security and release-control work. Existing controls remain; focus on canonical data and knowledge collection. PHA-101 documentation reconciliation merged; inventory-drift improvements when relevant.
- Continue PHA-81, PHA-63/PHA-65 and PHA-57 under existing security and source-of-truth rules.

PHA-98: main and PR #80 report all six CI checks successful; the earlier failure is no longer active. Historical failure logs were not available. See Linear for task closure evidence.
