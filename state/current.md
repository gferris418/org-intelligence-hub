# Current State

Last updated: 2026-12-25 (Asia/Dhaka)
Updated by: ChatGPT (PHA-100)
Paper definition version: v0.3

This is the canonical current operational snapshot. Historical evidence lives in `state/handoff-log.md` and Git history; live task status lives in Linear. The repository revision below is an observed baseline, not a claim about the current HEAD of this file.

## Summary

`org-intelligence-hub` is the private, model-agnostic policy and context hub for the AI Intelligence & Opportunity System: multi-company, multi-country, multi-sector and domain-neutral. Keep identity separate from contextual roles, and distinguish evidence-bearing assertions from classification tags. See `AGENTS.md` for startup.

## Repository evidence

Observed main baseline: `dec7e42f4a344f61604c3bad7eb413f7ffd1ccd4` (PR #83 merged). All six CircleCI contexts reported success: validate, validate-sql, semantic-pilot, ai-evals, dependency-audit and secret-scan. [Workflow evidence](https://app.circleci.com/workflow/5732c1e1-72d5-4833-a3a9-c477740f7788).

- Git contains the role-neutral contextual catalogue, revision-aware role assignments, additive migration 016, deterministic source reconciliation and disposable materialization rehearsal (PRs #72–#75). Legacy identities and existing UIDs are preserved. Actual-source review and owner-approved production cutover remain separate.
- The metadata application profile, ledger-linked intake checks and typed assertions for sector participation, government mandates and appointments are merged (PRs #76–#78). PHA-98 deterministic timestamp repair (PR #79) is merged.
- The identifier ledger contains 989 entries at the observed baseline; `registry/identifiers.json` remains authoritative.
- PR #80 restricts the approval gateway to simulation, rejects asymmetric scope and external executors, and labels simulated outcomes. Caller-supplied approvals are not authenticated. No live execution authorization follows from an allow result.
- Deterministic AI replay is implemented in CI; live-model evidence is not implied by an offline pass.

## Live platform state

Previously verified cutover: Neon production schema v15, 2026-12-25 03:54 UTC / 09:54 Asia/Dhaka. Project `dawn-paper-29377443`, branch `br-wandering-silence-bik1qqw3`, database `neondb`, region `aws-ap-southeast-1`, PostgreSQL 17.12. Two own-company seed rows and 7,727 classification rows were recorded at cutover; all other public tables were empty then. See `db/README.md` section 18 for dated evidence.

Read-only catalog reinspection on 2026-12-25 confirmed PostgreSQL 17.12, 12 forced-RLS tables, 12 public policies, four invoker views and five shared tables without RLS. The application owner login has no superuser, bypass-RLS, role-creation or database-creation privilege, no role memberships and no direct CRUD privileges on internal mapping tables. Broad public CRUD remains available to the owner login. Inspection used the administrative connection; actual service-client privilege segregation and scoped access remain unverified (PHA-102). No production writes were made.

A further read-only query confirmed two own-company rows, 7,727 classification records, one registered owner-login mapping and no contextual identity schema. Migration 016 is present in Git but production cutover is not authorized by that fact. Git-to-Neon production synchronization remains disabled pending a separate owner decision.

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

- Urgent: PHA-100 — signed-receipt verifier and transactional audit/replay prototype merged in PR #82. Bounded validity, explicit store initialization, audience binding and key rotation/revocation merged in PR #83. Disposable recovery tests and operator acceptance checklist proposed; actual owner key custody, native isolation, recovery acceptance and live authorization remain unverified. Keep external execution disabled.
- Urgent: PHA-53 — verify enforceable branch protection or owner-controlled write credentials.
- High: PHA-101 — canonical status and documentation reconciliation; review current issue and PR evidence in Linear.
- High: PHA-102 — finish live catalog/access verification and record residual risks; no production synthetic writes.
- High: PHA-103 — controlled live-model release evidence, with synthetic data and approved budget/provider.
- PHA-86/89 — actual-source identity migration and owner-approved cutover; PHA-94/95/96/99 — assertion persistence, external reference validation, competency queries and pilot. Verify latest issue status in Linear rather than treating this work list as a status mirror.
- Continue PHA-81, PHA-63/PHA-65 and PHA-57 under existing security and source-of-truth rules.

PHA-98: main and PR #80 report all six CI checks successful; the earlier failure is no longer active. Historical failure logs were not available. See Linear for task closure evidence.
