# Security remediation

## Single-owner operating model

The canonical statement of the single-owner operating model is in [`policies/security-approvals.md`](../policies/security-approvals.md#single-owner-operating-model).

Frameworks: NIST CSF 2.0, AI RMF, STRIDE, OWASP ASVS and LLM security guidance, least privilege, TDD and SRE. These are design references, not certification claims.

PHA-56 / AUD006: repository evidence and live platform state are recorded separately. A Git merge does not by itself prove live Neon state.

## Repository evidence

Source: `main` @ `ab3c3f1` (PR #56), recorded 2026-12-25 03:54 UTC / 09:54 UTC+6.

- Schema v15 is defined in `db/neon-schema.sql`. The v13-to-v15 upgrade path is `db/migrations/014-authenticated-tenant-scope.sql`.
- CircleCI native `validate-repository` (`validate`, `validate-sql`, `semantic-pilot`) passed on `main` (`ab3c3f1`, PR #56). GitHub check: CircleCI workflow `30c6dac3-6fca-48bf-aa4d-02a98c22c801`, completed 2026-12-25 03:31:42 UTC / 09:31:42 UTC+6.
- Canonical company records remain in `registry/companies.yaml`. Git-to-Neon sync is tracked separately (PHA-57) and is not configured.
- PHA-52 repository review of tenant restrictions is recorded below. That review does not change schema v15 and does not by itself prove live Neon state.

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
- AUD-005/006: repository schema v15 is on `main` @ `ab3c3f1`. Live Neon production is independently verified at schema v15 as of 2026-12-25 03:54 UTC / 09:54 UTC+6. Keep those two records separate on later updates.
- AUD-007: Git-to-Neon worker must use revision checkpoints, idempotency, reconciliation and retry/dead-letter handling.
- AUD-008: approval gateway must bind authenticated approver, tenant, action, payload digest, expiry and single-use execution key; deny by default.
- AUD-009: run seeded agent scenarios with isolated fixtures and no real external side effects.
- AUD-010: M365 is authority for confidential originals; derived data inherits classification. No confidential replica until scope and retention are approved.
- AUD-011/012: full-history secret scan, immutable CI dependencies and dependency integrity verification remain open.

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
