# Security remediation

## Single-owner operating model

The canonical statement of the single-owner operating model is in [`policies/security-approvals.md`](../policies/security-approvals.md#single-owner-operating-model).

Frameworks: NIST CSF 2.0, AI RMF, STRIDE, OWASP ASVS and LLM security guidance, least privilege, TDD and SRE. These are design references, not certification claims.

PHA-56 / AUD006: repository evidence and live platform state are recorded separately. A Git merge does not by itself prove live Neon state.

## Repository evidence

Source: `main` @ `711369f` (PR #55), recorded 2026-12-25 03:00 UTC / 09:00 UTC+6.

- Schema v15 is defined in `db/neon-schema.sql`. The v13-to-v15 upgrade path is `db/migrations/014-authenticated-tenant-scope.sql`.
- CircleCI native `validate-repository` (`validate`, `validate-sql`, `semantic-pilot`) passed on `main` (`711369f`, PR #55).
- Canonical company records remain in `registry/companies.yaml`. Git-to-Neon sync is tracked separately (PHA-57) and is not configured.

## Live platform state

Independently re-checked read-only on 2026-12-25 03:00 UTC / 09:00 UTC+6. Cutover facts match the verified observation window of 2026-12-25 ~02:50 UTC / 08:50 UTC+6, source `main` @ `711369f`. Post-cutover checks were read-only; no synthetic write fixtures were run on production.

- Neon production (`org-intelligence-hub`, project `dawn-paper-29377443`, `aws-ap-southeast-1`, Postgres 17.12, branch `main` / `br-wandering-silence-bik1qqw3`, database `neondb`) was upgraded from v13 to **v15** by applying `db/migrations/014-authenticated-tenant-scope.sql` (48 statements in a single transaction).
- Pre-cutover recovery point: reused existing manual snapshot `snap-blue-hat-bix95ttn` (`pha-70-precutover-rehearsal-20261225`, LSN `0/2F15B70`, `2026-12-24 23:08:52 UTC` / `2026-12-25 05:08:52 UTC+6`), which remains intact. Rehearsal branches (`v15-rehearsal-20261225`, `pha-70-restore-rehearsal-20261225`) remain intact pending owner cleanup decision.
- Post-cutover verification: 12/12 forced-RLS tables, 12/12 active `session_user` policies (8 `tenant_isolation` + 4 `tenant_scope`), 4/4 `security_invoker=true` views, `own_companies_status_check` allows `('active', 'inactive', 'planned', 'unknown')` with default `'unknown'`.
- Owner login (`oih_owner`): created in SQL (`NOSUPERUSER`, `NOBYPASSRLS`, `NOCREATEROLE`, `NOCREATEDB`, no `neon_superuser` membership), least-privilege `public` grants (21 relations + 2 sequences), zero grants on `oih_security.login_scope` or `oih_security.owner_logins`, registered in `oih_security.owner_logins`.
- Two-company seed inserted and reconciled against `registry/companies.yaml`: `OWN-BD-ACCESS-ASIA` (Access Asia Limited, `BD`, `status='unknown'`) and `OWN-AE-ACCESS-ASIA-MENA` (AccessAsia MENA FZCO, `AE`, `status='unknown'`). Row counts: `ref_classification_codes` = 7,727, `own_companies` = 2, all other 15 tables = 0.

## Deployment gates

- AUD-001: retain existing spoofing protections; no new custom identity mapping or owner-wide provisioning project. Native platform authorization is the target model.
- AUD-002: preserve confidentiality, data integrity and existing access safeguards. Review redundant tenant restrictions through tested compatibility changes (`PHA-52`). No independent live grant audit required.
- AUD-003: owner must enable enforceable branch protection or restrict write credentials; no production launch without verification.
- AUD-004: retain repository regression and migration tests; test company attribution and consolidated reporting without requiring live access verification.
- AUD-005/006: repository schema v15 is on `main` @ `711369f`. Live Neon production is independently verified at schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6. Keep those two records separate on later updates.
- AUD-007: Git-to-Neon worker must use revision checkpoints, idempotency, reconciliation and retry/dead-letter handling.
- AUD-008: approval gateway must bind authenticated approver, tenant, action, payload digest, expiry and single-use execution key; deny by default.
- AUD-009: run seeded agent scenarios with isolated fixtures and no real external side effects.
- AUD-010: M365 is authority for confidential originals; derived data inherits classification. No confidential replica until scope and retention are approved.
- AUD-011/012: full-history secret scan, immutable CI dependencies and dependency integrity verification remain open.

## Rollout

Schema v15, the non-BYPASSRLS owner login `oih_owner`, and the two-company seed are live on Neon production. Use reviewed migrations and disposable database tests for later schema changes. The owner manages live credentials and permissions directly. Do not remove existing safeguards without a tested compatibility change (`PHA-52`). Production deployment remains owner-controlled. Rehearsal branches and the pre-cutover snapshot stay in place until the owner decides cleanup.

Threats: spoofed tenant identity, unauthorized policy edits, cross-tenant joins, prompt injection, replayed approvals, stale synchronization, confidential derived data leakage. Each remaining gate needs independent evidence before closure.
