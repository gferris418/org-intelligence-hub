# Security remediation

## Single-owner operating model

The canonical statement of the single-owner operating model is in [`policies/security-approvals.md`](../policies/security-approvals.md#single-owner-operating-model).

Frameworks: NIST CSF 2.0, AI RMF, STRIDE, OWASP ASVS and LLM security guidance, least privilege, TDD and SRE. These are design references, not certification claims.

PHA-56 / AUD006: repository evidence and live platform state are recorded separately. A Git merge does not by itself prove live Neon state.

## Repository evidence

Source: `main` @ `1982085` (PR #59), recorded 2026-12-25 04:35 UTC / 10:35 UTC+6.

- Schema v15 is defined in `db/neon-schema.sql`. The v13-to-v15 upgrade path is `db/migrations/014-authenticated-tenant-scope.sql`.
- Canonical company records remain in `registry/companies.yaml`. Git-to-Neon sync is tracked separately (PHA-57) and is not configured.
- PHA-52 repository review of tenant restrictions is recorded below. That review does not change schema v15 and does not by itself prove live Neon state.
- Vulnerability reporting is defined in `SECURITY.md`. PHA-61 / AUD011 and PHA-62 / AUD012 landed on `main` in PR #58 (`621c7a1`).
- PHA-58 / AUD-008 approval gateway landed on `main` in PR #59 (`1982085`).
- This branch proposes PHA-59 / AUD-009 executable AI evaluations. AUD-009 is not closed on `main` until the pull request merges.

## Live platform state

Independently re-checked read-only on 2026-12-25 03:54 UTC / 09:54 UTC+6 against Neon project `org-intelligence-hub` (`dawn-paper-29377443`). Cutover facts below still match the verified observation window of 2026-12-25 ~02:50 UTC / 08:50 UTC+6. Post-cutover checks were read-only; no synthetic write fixtures were run on production.

- Neon production (`org-intelligence-hub`, project `dawn-paper-29377443`, `aws-ap-southeast-1`, Postgres 17.12, branch `main` / `br-wandering-silence-bik1qqw3`, database `neondb`) was upgraded from v13 to **v15** by applying `db/migrations/014-authenticated-tenant-scope.sql` (48 statements in a single transaction).
- Pre-cutover recovery point: reused existing manual snapshot `snap-blue-hat-bix95ttn` (`pha-70-precutover-rehearsal-20261225`, LSN `0/2F15B70`, `2026-12-24 23:08:52 UTC` / `2026-12-25 05:08:52 UTC+6`), which remains intact. Rehearsal branches (`v15-rehearsal-20261225`, `pha-70-restore-rehearsal-20261225`) remain intact pending owner cleanup decision.
- Post-cutover verification, reconfirmed 2026-12-25 03:54 UTC / 09:54 UTC+6: 12/12 forced-RLS tables, 12/12 active `session_user` policies (8 `tenant_isolation` + 4 `tenant_scope`), 4/4 `security_invoker=true` views, `own_companies_status_check` allows `('active', 'inactive', 'planned', 'unknown')` with default `'unknown'`. Shared/reference tables `entities`, `entity_aliases`, `people`, `ref_classification_codes`, and `ref_classification_crosswalks` have RLS disabled.
- Owner login (`oih_owner`): created in SQL (`NOSUPERUSER`, `NOBYPASSRLS`, `NOCREATEROLE`, `NOCREATEDB`, no `neon_superuser` membership), least-privilege `public` grants (21 relations + 2 sequences), zero grants on `oih_security.login_scope` or `oih_security.owner_logins`, registered in `oih_security.owner_logins`. Reconfirmed 2026-12-25 03:54 UTC / 09:54 UTC+6: `oih_owner` remains `NOSUPERUSER`, `NOBYPASSRLS`, `NOCREATEROLE`, `NOCREATEDB`.
- Two-company seed inserted and reconciled against `registry/companies.yaml`: `OWN-BD-ACCESS-ASIA` (Access Asia Limited, `BD`, `status='unknown'`) and `OWN-AE-ACCESS-ASIA-MENA` (AccessAsia MENA FZCO, `AE`, `status='unknown'`). Row counts reconfirmed 2026-12-25 03:54 UTC / 09:54 UTC+6: `ref_classification_codes` = 7,727, `own_companies` = 2, all other 15 tables = 0.

## Deployment gates

- AUD-001: retain existing spoofing protections; no new custom identity mapping or owner-wide provisioning project. Native platform authorization is the target model.
- AUD-002: preserve confidentiality, data integrity and existing access safeguards. PHA-52 compatibility review is recorded below. No independent live grant audit required.
- AUD-003: owner must enable enforceable branch protection or restrict write credentials; no production launch without verification.
- AUD-004: retain repository regression and migration tests; test company attribution and consolidated reporting without requiring live access verification.
- AUD-005/006: repository schema v15 is on `main` @ `621c7a1`. Live Neon production is independently verified at schema v15 as of 2026-12-25 03:54 UTC / 09:54 UTC+6. Keep those two records separate on later updates.
- AUD-007: Git-to-Neon worker must use revision checkpoints, idempotency, reconciliation and retry/dead-letter handling.
- AUD-008 / PHA-58: `runtime/guardrails/approval_gateway.py` enforces fail-closed approval at the execution boundary: exact action digest binding, UTC expiry, single-use consumption, policy precedence, authority limits, and redacted hash-chained audit evidence. Native platform login remains the access boundary; no custom login system is added. CLI: `scripts/approval_gateway.py`. Tests: `scripts/test_approval_gateway.py`. Merged in PR #59.
- AUD-009 / PHA-59: proposed on this branch. `scripts/run_evals.py` replays seeded and added synthetic fixtures through `runtime/evals/` with isolated data and no external side effects. Deterministic CI reports `execution_mode: deterministic` and `live_model_status: not_executed_in_offline_ci`. Thresholds live in `evals/manifest.json`. CircleCI job `ai-evals` stores the JSON report. Tests: `scripts/test_evals.py`.
- AUD-010: M365 is authority for confidential originals; derived data inherits classification. No confidential replica until scope and retention are approved.
- AUD-011 / PHA-61: CircleCI `secret-scan` installs Gitleaks 8.30.1 after SHA-256 verification of the release tarball and scans full Git history plus the working tree. Working-tree regex checks in `scripts/validate.py` remain in place. No `.gitleaks.toml` allowlist is used.
- AUD-012 / PHA-62: CircleCI Docker images are pinned to manifest-list digests; Python dependencies install with `--require-hashes` from `requirements-dev.txt`, `requirements-semantic.txt`, and `requirements-audit.txt`; CircleCI `dependency-audit` runs `pip-audit` and writes CycloneDX SBOMs.

## PHA-52 / AUD-002 tenant-restriction compatibility review

Reviewed 2026-12-25 03:54 UTC / 09:54 UTC+6 against repository schema v15 (`db/neon-schema.sql`, `db/migrations/014-authenticated-tenant-scope.sql`, `db/tests/tenant-isolation.sql`) and the live Neon observation above. No production writes were made.

Finding: every remaining tenant restriction is intentional defense-in-depth. None is genuinely redundant, and none can be removed or simplified without changing v15 authorization, integrity, or fail-closed behavior. Schema, policies, constraints, and views are therefore left intact. `db/tests/tenant-isolation.sql` now locks the reviewed catalog invariants and isolation behavior on disposable databases.

Cross-cutting layers, all retained:

- `ENABLE ROW LEVEL SECURITY` plus `FORCE ROW LEVEL SECURITY` on the 12 tenant tables. `FORCE` is required so the table owner does not silently bypass RLS.
- One policy per forced-RLS table, with both `USING` (read/update/delete visibility) and `WITH CHECK` (insert/update write checks). The two clauses do different jobs.
- Authenticated `session_user` mapping through `oih_security.is_owner()` and `oih_security.company_id()`. Client-set GUCs are ignored.
- Foreign keys from tenant columns to `own_companies(id)` enforce referential integrity. RLS enforces authorization. A valid company ID is not the same as permission to see or write that company's rows.
- `CHECK` and `NOT NULL` constraints enforce identity format, status vocabularies, required fields, and value ranges. They do not replace RLS.
- Nullable `own_company_id` (and empty `intelligence_notes.own_company_ids`) keeps unscoped rows administrator-only. Making those columns `NOT NULL` would be a data-model change, not a cleanup.
- The four reporting views use `security_invoker=true` and do not repeat tenant predicates. Without invoker rights, a view owner could bypass underlying RLS. View `WHERE` clauses filter temporal/status presentation only.

Candidates considered and kept:

- `tenant_isolation` includes `company_id() IS NOT NULL`; `tenant_scope` relies on `NULL` equality failing closed. Both deny unmapped logins. Unifying the predicates would be a production policy rewrite with no compatibility benefit.
- `intelligence_notes` requires exact `own_company_ids = ARRAY[company_id()]`. Mixed-company or empty arrays stay hidden from scoped logins. Relaxing that match would widen access.
- Shared/reference tables have no RLS by design. Adding RLS there would be a new restriction, not removal of a duplicate.

### Forced-RLS tables (`tenant_isolation`)

| Table | Tenant column | Other retained restrictions | Compatibility conclusion |
|---|---|---|---|
| `opportunities` | nullable `own_company_id` FK | `tenant_isolation`; ID/status/confidentiality CHECKs; `title`/`status` `NOT NULL` | Keep. FK, CHECKs, and RLS cover integrity vs authorization. Unscoped rows stay owner-only. |
| `decisions` | nullable `own_company_id` FK | `tenant_isolation`; decision/state/target CHECKs; required decision fields `NOT NULL` | Keep. Same split of duties as `opportunities`. |
| `projects` | nullable `own_company_id` FK | `tenant_isolation`; ID/status/confidentiality CHECKs; optional `opportunity_id` FK | Keep. Parent-opportunity FK does not isolate tenant rows. |
| `intelligence_notes` | `own_company_ids text[] NOT NULL DEFAULT '{}'` | `tenant_isolation` exact-array match; provenance/confidentiality CHECKs | Keep. Array `NOT NULL` is integrity; exact match is fail-closed tenant scope. Empty or mixed arrays remain owner-only. |
| `temporal_events` | nullable `own_company_id` FK | `tenant_isolation`; append-only trigger; valid-range CHECKs; feeds `v_current_temporal_events` | Keep. Append-only history and RLS are independent. View isolation depends on `security_invoker=true`. |
| `indicators` | nullable `own_company_id` FK | `tenant_isolation`; append-only trigger; value/range CHECKs; feeds `v_latest_indicators` | Keep. Same as `temporal_events`. |
| `forecasts` | nullable `own_company_id` FK | `tenant_isolation`; prediction/status CHECKs; feeds `v_open_forecasts` | Keep. Status CHECKs do not isolate tenants. |
| `opportunity_awards` | nullable `own_company_id` FK | `tenant_isolation`; required `opportunity_id` FK; feeds `v_upcoming_renewals` | Keep. Award-to-opportunity FK does not replace tenant RLS. |

### Forced-RLS tables (`tenant_scope`)

| Table | Tenant column | Other retained restrictions | Compatibility conclusion |
|---|---|---|---|
| `own_companies` | primary key `id` | `tenant_scope` (`id = company_id()`); ID format CHECK; `status NOT NULL` with `unknown` allowed | Keep. Scoped logins see only their company row. Status CHECK is registry compatibility, not tenant isolation. |
| `entity_edges` | nullable `own_company_id` FK | `tenant_scope`; required endpoints; uniqueness on `(from_id, relation, to_id, effective_from)` | Keep. Unscoped edges stay owner-only. Uniqueness is graph integrity. |
| `telemetry_runs` | nullable `own_company_id` FK | `tenant_scope`; required worker/status/start fields | Keep. Unscoped telemetry stays owner-only. |
| `party_roles` | nullable `own_company_id` FK | `tenant_scope`; ID/party/status CHECKs; `valid_from NOT NULL` | Keep. Role CHECKs do not isolate tenants. Unscoped roles stay owner-only. |

### Shared/reference tables (no RLS)

| Table | Tenant-related columns | Other retained restrictions | Compatibility conclusion |
|---|---|---|---|
| `entities` | `own_company_ids text[] NOT NULL DEFAULT '{}'` | ID/type/status CHECKs; no RLS | Keep shared. Dimension tags are not an access-control boundary. |
| `entity_aliases` | none | `entity_id` FK; unique `(entity_id, alias)`; no RLS | Keep shared. Alias integrity only. |
| `people` | none | ID/status/confidentiality CHECKs; no RLS | Keep shared. Canonical person identity is not company-partitioned. |
| `ref_classification_codes` | none | composite primary key; no RLS | Keep shared global reference data. |
| `ref_classification_crosswalks` | none | mapping-type CHECK; FKs to classification codes; no RLS | Keep shared global reference data. |

### `security_invoker=true` views

| View | Underlying table | View filter | Compatibility conclusion |
|---|---|---|---|
| `v_current_temporal_events` | `temporal_events` | current, non-superseded, non-retraction rows | Keep invoker mode. Temporal filter is not a tenant filter. |
| `v_latest_indicators` | `indicators` | latest non-superseded observation per indicator/subject/company | Keep invoker mode. Recency filter is not a tenant filter. |
| `v_open_forecasts` | `forecasts` | `status = 'open'` | Keep invoker mode. Status filter is not a tenant filter. |
| `v_upcoming_renewals` | `opportunity_awards` | non-terminated awards with a current/future renewal or end date | Keep invoker mode. Renewal filter is not a tenant filter. |

Disposable-database evidence: `db/tests/tenant-isolation.sql` asserts the 12/8/4/4 catalog counts, confirms the five shared tables have RLS off, and checks owner, scoped, and unmapped visibility across the remaining tenant tables and four views. Live Neon production was inspected read-only only; synthetic fixtures stay off production.

## Rollout

Schema v15, the non-BYPASSRLS owner login `oih_owner`, and the two-company seed are live on Neon production. Use reviewed migrations and disposable database tests for later schema changes. The owner manages live credentials and permissions directly. PHA-52 found no redundant tenant restriction that can be removed without changing v15 behavior; existing safeguards stay in place. Production deployment remains owner-controlled. Rehearsal branches and the pre-cutover snapshot stay in place until the owner decides cleanup.

Threats: spoofed tenant identity, unauthorized policy edits, cross-tenant joins, prompt injection, replayed approvals, stale synchronization, confidential derived data leakage. Each remaining gate needs independent evidence before closure.

## PHA-102 — targeted live catalog observation (2026-12-25)

Read-only inspection confirmed 12 forced-RLS tables, 12 public policies, four security-invoker views and five shared tables without RLS, consistent with the v15 table inventory. The `oih_owner` login has no superuser, BYPASSRLS, CREATEROLE or CREATEDB flags, no direct role memberships and no CRUD access to the internal mapping tables; it has broad CRUD permissions on public relations. This was a catalog inspection through the database owner connection, not an actual scoped application-login test or complete client credential inventory. Before autonomous production writing, verify credential segregation and scoped client access; no synthetic writes or permission changes on production. Current observations belong in `state/current.md`; Linear PHA-102 tracks remaining work.
