# Database: Neon (Serverless Postgres + pgvector)

Neon is the primary structured database. The repository (Markdown/YAML) stays the human-readable source of truth for policies and registry definitions; Neon holds structured, queryable records for search, scoring, relationships, and telemetry.

Neon was chosen by the owner as the primary structured database. See `state/current.md` for the separately observed repository and live deployment state (PHA-56 / AUD006), and sections 15 and 18 for schema and dated cutover evidence. The connection string is a secret and is never stored in this repository. Storage routing lives in `catalog/storage-routing.yaml`; records are plain Markdown, YAML, JSON, and SQL.

## 1. Create the Neon project (free tier)

1. Sign in to Neon and create a new project (choose a region close to where most work runs).
2. Use a dedicated database for this system (e.g., the project's default database, or create one named for this hub).
3. Check Neon's current free-tier limits before relying on them; free-tier quota and rate-limit hits are a telemetry metric.
4. Copy the connection string from the Neon console. It is a **secret**.

## 2. Enable pgvector

`db/neon-schema.sql` runs:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
```

Neon supports `pgvector`; no separate install is needed. `pg_trgm` supports fuzzy alias matching.

## 3. Run the schema

```bash
psql "$DB_PRIMARY_URL" -f db/neon-schema.sql
```

The script is wrapped in a transaction and uses `IF NOT EXISTS`, so it is safe to re-run on a database created by this version. It defines the schema for a **new** database; if an older version was already applied, write a migration instead.

Tables:

| Table | Purpose |
|---|---|
| `own_companies` | Our operating companies (`OWN-*`) |
| `entities` | Business Ontology objects: buyers, suppliers, products, with dimension tags and object metadata |
| `entity_aliases` | Name variations and aliases |
| `entity_edges` | Relationships between objects (knowledge graph) |
| `opportunities` | `OPP-*` pursuit records |
| `projects` | `PRJ-*` won projects |
| `intelligence_notes` | Normalized emails, articles, tenders, documents; optional metadata subtypes, rights, source provenance, and deduplication/correction lineage (schema v7) |
| `decisions` | Decision Ontology records |
| `telemetry_runs` | Agent/automation run logs and lean metrics |
| `people` | Canonical person identities (`PER-*`), Party-Role pattern |
| `party_roles` | Time-bounded, many-to-many role assignments (`ROLE-*`) linking people or organizations to target organizations |
| `opportunity_awards` | Post-award records (`AWD-*`) for any tracked opportunity outcome, linked to `opportunities` (schema v10) |
| `temporal_events` | Append-only bitemporal events (`TEV-*`): valid time (`valid_from`, `valid_to`) vs recorded time (`recorded_at`), `scale_level`, corrections via `supersedes_event_id` (schema v9) |
| `indicators` | Append-only bitemporal indicator observations (`OBS-*`) across macro/meso/micro scales, revisions via `supersedes_obs_id` (schema v9) |
| `forecasts` | First-class forecasts (`FCST-*`) with `factor_snapshot`, resolution, error score, and `factor_attribution` (schema v9) |

Dimension columns across tables: `own_company_id` (or `own_company_ids`), `country_code`, `sector`, `domain`, `industry`.

## 4. Store the connection string securely

- GitHub Actions: add a repository secret named `DB_PRIMARY_URL` (Settings → Secrets and variables → Actions).
- Local machine: put `DB_PRIMARY_URL=...` in a local `.env` file that is git-ignored.
- Never commit the connection string, paste it into Markdown, or print it in logs. `catalog/storage-routing.yaml` refers to it only as `env:DB_PRIMARY_URL`.

## 5. Vector search: Flat now, HNSW later

- Embedding columns use `vector` without a fixed dimension until the embedding model is chosen.
- **Up to ~20k rows:** no vector index. Use **Flat exact search** (sequential scan with `ORDER BY embedding <=> $1`). It is exact and simple.
- **Past ~50k rows:** fix the dimension (`ALTER COLUMN ... TYPE vector(N)`) and add an **HNSW** index.
- Between ~20k and ~50k rows, measure query time before adding an index.
- Skip IVF-PQ and DiskANN.
- Always combine vector search with dimension and canonical ID filters, full-text search, and the reranker step (`policies/agent-operations.md`).

## 6. Why PostgreSQL + `entity_edges` instead of a graph database

- Relationships (own companies ↔ buyers ↔ suppliers ↔ products ↔ opportunities ↔ projects ↔ decisions) are explicit rows in `entity_edges` with relation type, provenance, and validity dates.
- Multi-hop questions ("which suppliers won past opportunities with this buyer?") are answered with SQL joins or recursive CTEs.
- One database keeps relational records, full-text search, vectors, and graph edges together, with one set of credentials, backups, and free-tier limits.
- A separate Neo4j/GraphDB server would add another system to host, secure, sync, and pay for, without a clear benefit at this scale. Revisit only if relationship queries become too complex or slow in SQL.

## 7. Loading registry seed data (optional)

After the schema is applied, `registry/*.yaml` entries can be loaded into `own_companies`, `entities`, and `entity_aliases`. The sync direction is fixed: **Git (YAML) is the sole source of truth**, and sync is one way, Git → Neon (see section 12).

## 8. Hybrid search: RRF, language-aware full-text search, and chunking

- **Indexes today:** generated `tsvector` columns with GIN indexes (full-text), trigram indexes (aliases and names), and `pgvector` `embedding` columns (semantic similarity). Full-text columns are generated with the `simple` configuration.
- **Reciprocal Rank Fusion (RRF):** run full-text and vector searches separately, take the top candidates from each, and merge them by rank: `score(d) = sum over lists of 1 / (k + rank_in_list(d))`, default `k = 60`. RRF avoids comparing `ts_rank` scores with cosine distances, which are on different scales. Then apply the reranker (`policies/agent-operations.md`, section 2).
- **Language-aware full-text search:** use `intelligence_notes.language`. For `en`, use `to_tsvector('english', ...)` / `websearch_to_tsquery('english', ...)` so words are stemmed. For `bn` (Bangla), other languages, mixed text, or unknown language, use `simple`. Changing a generated column's configuration needs a migration; until then, language-specific matching can use query-time expressions.
- **Optional document chunking (deferred schema extension):** `intelligence_note_chunks` with `note_id`, `chunk_index`, `text`, `search_vector`, `embedding`, and `page_ref`. Chunks let long tender PDFs match on the relevant passage and cite the page. Add this table only once retrieval evaluations on long tender PDFs show that whole-note indexing falls short.
- **Currency:** `opportunities.currency` must be an ISO 4217 code (`^[A-Z]{3}$`) or null (schema v8). The same rule applies to `indicators.currency` and `forecasts.currency` (schema v9).

## 9. Relation vocabulary

- `entity_edges.relation` holds a predicate from the controlled vocabulary `registry/relations.yaml` (schema `schemas/relation.schema.json`), read as subject (`from_id`) -> predicate (`relation`) -> object (`to_id`).
- Use only approved predicates; propose new ones through a pull request. The database does not yet enforce the vocabulary with a constraint; CI validates the vocabulary file itself.

## 10. Bitemporal history, forecasts, and live-state views (schema v9)

See `policies/forecasting-and-calibration.md`.

- **Bitemporal:** `temporal_events` and `indicators` keep valid time (`valid_from`, `valid_to`: when the fact held in the real world) separate from recorded time (`recorded_at`: when the system learned it).
- **Append-only:** triggers reject `UPDATE` and `DELETE` on `temporal_events` and `indicators`. A correction or revision is a new row with `supersedes_event_id` or `supersedes_obs_id`. To reconstruct "what we knew on date X", use only rows with `recorded_at <= X` that were not superseded by a row recorded on or before X.
- **Forecasts:** `forecasts.forecast_id` matches `^FCST-[0-9]{4}-[0-9]{4,}$`; `status` is `open`, `resolved`, or `voided`; a resolved forecast must have `resolved_at`, `error_metric_name`, and `error_value`. The prediction and `factor_snapshot` stay as written.
- **Indexes:** on time (`valid_from`/`valid_to`, `recorded_at`, `made_at`, `target_date`), `scale_level`, and subject.
- **Live-state views:**
  - `v_current_temporal_events`: events not superseded, valid now, not retractions.
  - `v_latest_indicators`: latest non-superseded observation per indicator, subject, and own company.
  - `v_open_forecasts`: forecasts with `status = 'open'`.
- **Upgrades:** the v9 section uses `IF NOT EXISTS` / `CREATE OR REPLACE`, so applying this file to a database created by an earlier version adds the new tables, triggers, and views without touching existing data.

## 11. 360° commercial intelligence (schema v10)

- **Upstream stages:** `opportunities.status` accepts `signal`, `hypothesis`, and `pre_solicitation` ahead of `intake`; all earlier values are kept. Optional upstream fields: `upstream_signal_type`, `programme_ref`, `hypothesis_rationale`, `hypothesis_provenance_tier` (`verified`, `reported`, `inferred`), `expected_solicitation_date`.
- **Competitors:** `opportunities.competitor_ids` (`text[]`) holds canonical organization IDs, and `opportunities.competitors` (`jsonb` array) holds details such as `{org_id, is_incumbent, expected_role, estimated_strength, notes}`. No separate competitor registry.
- **Partnerability:** supplier rows in `entities` may carry `partner_types` (`text[]`, checked against the allowed values) and `partnerability` (`jsonb` object).
- **Post-award:** `opportunity_awards` (`award_id` matches `^AWD-[0-9]{4}-[0-9]{4,}$`, `opportunity_id` references `opportunities`) records `our_outcome`, winner, `awarded_value` with ISO 4217 `currency`, award and contract dates, `renewal_window_date`, and `post_award_status`.
- **View `v_upcoming_renewals`:** awards whose `renewal_window_date` or `contract_end_date` is today or later, excluding `terminated`, with `next_renewal_date`. These feed future pre-solicitation signals.
- **Upgrades:** the v10 section is safe to re-run. On a database created by v9 or earlier, it replaces the old `opportunities_status_check` once with the extended list and adds the new columns, constraints, table, and view.

## 12. Schema v11: missing columns, tenant Row-Level Security, and source-of-truth authority

### New columns (all `ADD COLUMN IF NOT EXISTS`, safe for a v10 → v11 upgrade)

| Table | Columns |
|---|---|
| `opportunity_awards` | `confidentiality_tier` (default Internal; Public, Internal, Confidential-NDA, Restricted), `retention_class` (permanent, project_plus_5y, tender_plus_2y, ephemeral_90d) |
| `intelligence_notes` | `content_state` (default active; draft, reviewed, active, superseded, archived), `steward` |
| `opportunities` | `lots` (jsonb array, default []), `decision_ids` (text[], default {}) |
| `temporal_events`, `indicators`, `forecasts` | `notes` |

### Login-based Row-Level Security (schema v15)

RLS is enabled and forced on the eight sensitive business tables and four additional scoped tables. Authentication uses the native PostgreSQL login (`session_user`), never a client-controlled `app.own_company_id` setting.

- An owner-authorized login entered by the database administrator in `oih_security.owner_logins` can access rows attributed to **all** owned companies and unassigned rows, subject to its normal SQL privileges. This is the sole-human consolidated reporting path, not a user-per-company account.
- An explicitly scoped service login in `oih_security.login_scope` can access only rows whose `own_company_id` matches its assigned company; for `intelligence_notes`, the array must equal its assigned company exactly. This deliberately does **not** allow shared multi-company or unassigned confidential records through scoped logins.
- Unmapped logins fail closed. If a login appears in both mappings, owner privileges take precedence, so the owner must control mapping-table writes and grant them to no service account.
- Native database authentication and permissions remain authoritative. `oih_security` functions use `SECURITY DEFINER` with a restricted search path. Never expose owner-mapping writes to service roles.
- Views use `security_invoker = true`, preserving RLS. `BYPASSRLS` and superuser roles always bypass policies and must not be application identities.
- Assign a distinct owner-authorized database login for consolidated access. Do not equate the default database/schema owner with a mapped application login or change production grants without separate review.

The repository schema reflects the approved design. Live production login `oih_owner` is registered in `oih_security.owner_logins` as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6; see section 18.

### Source-of-truth authority

Each data class has exactly one authority; sync is one way, from the authority to any mirror.

- **Git is the sole source of truth** (one-way sync Git → Neon when Neon is live): `policies/`, `frameworks/`, `skills/`, `schemas/`, `catalog/`, `registry/*.yaml`, `knowledge/`, `registers/decisions/DEC-*.md`, `registers/opportunities/OPP-*.md`, `registers/projects/PRJ-*.md`. Pre-Neon, also `registers/forecasts/FCST-*.md`, `AWD-*` summaries in the Post-award section of the linked `OPP-*.md`, and `LL-*` records beside the linked `OPP-*` or `PRJ-*`.
- **Neon is the sole source of truth** (live, independently verified schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6): `intelligence_notes` (large/overnight ingested corpus and vectors), `temporal_events` (`TEV-*`), `indicators` (`OBS-*`), `telemetry_runs`. In repository metadata these classes keep the label `neon_only_deferred`, meaning they have no Git home.

## 13. Schema v12: embedding metadata and decision exception logging

All changes are safe to re-run and work both on a fresh database and on a database created by v11.

- `entities`, `opportunities`, and `intelligence_notes` gain `embedding_model text` and `embedding_dim integer` (`ADD COLUMN IF NOT EXISTS`). Record both whenever a row's `embedding` is written, and compare vectors only when both match the query embedding (`frameworks/retrieval-protocol.md`).
- `decisions` gains `exception_reason text`, used when `decision_type = 'exception'`.
- The `decisions.decision_type` check also allows `standard` and `policy`. On an existing database the old check is dropped and recreated only if it does not yet allow `standard`.

## 14. Schema v13: product codes and international classification reference tables

All changes are additive and safe to re-run.

- `entities.product_codes jsonb NOT NULL DEFAULT '{}'::jsonb`, with GIN index `idx_entities_product_codes`. Mirrors optional `product_codes` in `registry/products.yaml` (HS 2022, CPC 2.1, UNSPSC, CPV, NSN, ECCN).
- `ref_classification_codes`: global, non-tenant reference table keyed by `(standard_code, code)`, with `parent_code`, `level_rank`, `level_name`, `title`, `edition`, `is_active`, and `metadata`. Indexed by parent, level, and a `pg_trgm` GIN index on `title` for fuzzy search.
- `ref_classification_crosswalks`: mappings between codes of different standards, with `mapping_type` (`exact`, `approximate`, `broader`, `narrower`, `split`, `merge`) and foreign keys to `ref_classification_codes`.
- Seeded standards: full WCO HS 2022 (21 sections, chapters including reserved 77, headings, 6-digit subheadings) and full UN ISIC Rev. 4 (sections, divisions, groups, classes). Git spines: `catalog/classifications/`.

## 15. Schema v15: owner-consolidated access and company status compatibility

- `db/neon-schema.sql` defines schema v15 for fresh databases. Existing v13 databases use `db/migrations/014-authenticated-tenant-scope.sql` as a reviewed v13 → v15 compatibility upgrade; the migration filename is retained to preserve established CI references.
- `oih_security.owner_logins` explicitly designates native PostgreSQL logins entitled to consolidated access. `oih_security.login_scope` retains strict single-company access for service logins. Neither trusts an arbitrary tenant GUC.
- Company status now accepts `unknown` to match `schemas/company.schema.json` and `registry/companies.yaml`. Existing status values are retained. The legacy migration also replaces the earlier status check without deleting records.
- SQL CI exercises the fresh schema twice, authenticates owner/scoped/unmapped role fixtures, and upgrades the immutable v13 baseline. A successful CI run is necessary before merge; it does not by itself prove live Neon state (PHA-56 / AUD006).
- **Historical repository evidence:** schema v15 was verified at `ab3c3f1` (see `state/current.md` for current evidence). **Live platform state:** production cutover is recorded in section 18. Later production changes still need owner approval, a recovery point, and disposable-copy testing. Never attach confidential documents or credentials to Git.

## 16. Datastore topology (flexible M:N)

`catalog/storage-routing.yaml` defines `datastore_topology` with three modes:

- `shared_multi_company`: one database holds multiple `OWN-*` companies. This is the default today (`DS-PRIMARY-SHARED`).
- `dedicated_per_company`: one database is dedicated to a single `OWN-*` company.
- `multi_db_per_company`: one `OWN-*` company routes different data classes, sensitivities, or regions to separate databases.

Every company-scoped table in every database must keep canonical `own_company_id` or existing `own_company_ids`, so a company or slice can move between shared and dedicated databases without a schema rewrite. Design for M:N in configuration now, and run one shared database today. An additional datastore is provisioned only after owner approval of a split trigger: jurisdiction or data residency, a JV or partner boundary, Restricted-NDA isolation, or an entity carve-out.

This informs PHA-55 and schema v15 RLS: on a shared database, a login listed in `oih_security.owner_logins` has consolidated access across `own_company_id` values, while a scoped service login in `oih_security.login_scope` stays limited to its assigned company. Unmapped logins fail closed. This section does not deploy schema changes.
Routing is configuration only: no matching or uniquely authorized destination means stop. Multi-company records require a common authorized destination; one authoritative writer per partition. Cross-database joins and transactions are not implied.

## 17. Neon integration verification and production cutover (PHA-69 / PHA-70)

### Evidence on 2026-12-25

- Native GitHub integration and credential setup: owner-confirmed; Actions credential test pending. Use the manual **Verify Neon integration** workflow on reviewed `main` only. It uses `NEON_API_KEY` and `NEON_PROJECT_ID` (variable or secret), reads branch metadata, verifies the expected project/default branch, prints no credentials or response body, and performs no SQL or infrastructure writes.
- Production branch `br-wandering-silence-bik1qqw3`: PostgreSQL 17.12, 8 forced-RLS tables, v15 login mapping tables absent; observations consistent with v13. Production own-company count was 0; canonical company registry has two entries. No production writes performed.
- Isolated copy `v15-rehearsal-20261225` (`br-square-math-bi682yt7`): the reviewed v13-to-v15 migration executed as 48 SQL statements in one transaction via authorized Neon connection (psql meta-command and outer transaction delimiters omitted). 12 forced-RLS tables, 12 matching policies, 4 security-invoker views. Reference classification count remained 7,727; crosswalk count remained 0.
- Four actual test logins (non-superuser, non-BYPASSRLS) verified owner-wide visibility, two independent company scopes, and unmapped denial on synthetic records. Spoofed tenant setting did not grant owner access; cross-company insertion rejected (SQLSTATE 42501); scoped service login cannot write either mapping table. Unknown company status accepted. Tests cover representative tables; full per-table production grants, all existing clients, backup/restore and broader write matrix remain unverified. Rehearsal branch contains synthetic fixtures; never promote it or treat it as a backup.
- `neondb_owner` has BYPASSRLS. Reserve it for controlled administration, never runtime application use. Rehearsal login credentials were not persisted in Git; no production roles or grants created.

### Owner-controlled deployment checklist

GitHub Free private repositories cannot enforce environment required-reviewer approvals. Do not put privileged production SQL credentials into repository-wide Actions secrets or add an automatically triggered production migration job. A reviewed manual dispatch is useful for non-writing verification only; production deployment remains a separately approved operator action. Review and minimize the Neon API key scope; repository secrets are accessible to authorized workflow editors, not intrinsically isolated by the job ref condition.

1. Before deployment, complete PHA-69, obtain approval under PHA-70 for the exact target and reviewed commit, inventory current clients, role memberships, grants and all tables; freeze production writers and reconcile actual row counts.
2. Capture an approved pre-change recovery point (Neon snapshot or separate verified backup, within plan limits); test restoration on an isolated copy, confirm retention and recovery owner. The observed history window is six hours; do not rely on it as the only backup. Never store database dumps or secrets in Git or workflow artifacts.
3. Stage the least-privilege grant and login mapping plan, including non-bypass owner login and separate scoped service logins. Stage and review the one-way Git-to-Neon seed for the missing canonical own-company rows, preserving their `unknown` status; do not execute it against v13, whose status constraint rejects that value. Keep clients disabled until the migration, approved seed, mappings and privileges are ready.
4. In the approved maintenance window, the owner or explicitly authorized operator connects directly to the verified production branch/database using a dedicated admin/migration credential from the secure store. Confirm target independently in Neon Console before execution. From the reviewed checkout, run `psql -v ON_ERROR_STOP=1 -f db/migrations/014-authenticated-tenant-scope.sql` with connection configured securely in the local operator environment. The migration itself is transactional; do not print connection strings. Only after the migration commits, execute the separately owner-approved canonical company seed (v15 accepts `unknown`); reconcile those rows against Git before inserting company-dependent login mappings. Apply separately reviewed mapping/grant changes and verify access before re-enabling clients.
5. Verify 12 forced-RLS tables, 12 policies, four invoker views, row-count and classification parity, correct company attribution, native owner/scoped/unmapped identity behavior, denied cross-company writes and mapping-table writes, and smoke tests against approved clients. Do not run synthetic write fixtures on production. Record sanitized evidence and approval.
6. On failure: stop clients and writes. If migration transaction failed, confirm rollback and pre-change state. If committed but validation fails, use the rehearsed owner-approved restore plan; reconcile any subsequent writes and explicitly approve any restore/cutover. No automatic destructive rollback, branch promotion or data deletion.
7. Once accepted, update deployment metadata through PR, track integration/sync separately (PHA-57), and request owner authorization to remove rehearsal resources when no longer needed.


### PHA-70 recovery rehearsal and access preparation — 2026-12-25

- Created manual snapshot `snap-blue-hat-bix95ttn` from production branch `br-wandering-silence-bik1qqw3` at LSN `0/2F15B70` (2026-12-24 23:08:52 UTC); no expiry returned by snapshot listing. Restored into separate branch `br-rough-hill-bifxt7jk` with finalize=false; do not promote either test branch.
- Verified empty schema diff, exact row counts for all 17 public tables (7,727 classification rows; remaining 16 tables empty), identical ordered classification content checksum `a52d295c8cc5f423e175982b3360aeca`, eight forced-RLS tables and no v15 mapping on both production and restored copy. This is an isolated restore rehearsal, not a production failover test. Confirm recovery retention and refresh the recovery point at the approved cutover if needed; do not assume an older snapshot contains later writes. Keep the free-tier snapshot quota in mind; no snapshot or branch deletion authorized.
- Production table ownership is `neondb_owner` for all 17 tables. Observed login roles `cloud_admin`, `neon_service`, and `neondb_owner` all have BYPASSRLS; no application login with RLS enforcement observed. Visible table grants were owner-only and the observed client connection was `neondb_owner` (inspection session; not a complete historical client inventory). Audit role memberships, PUBLIC and inherited privileges and confirm external clients before cutover.

**Proposed minimal first-access plan (not executed):** reserve existing admin credentials for migration and approved operator writes. Start with a dedicated non-superuser, NOBYPASSRLS, NOCREATEROLE, NOCREATEDB consolidated owner login with CONNECT, schema USAGE and explicit SELECT grants to approved intelligence tables; add its native login name to `oih_security.owner_logins`. No mapping-table grants or admin-role memberships. Keep service logins disabled until their workloads, specific grants and credentials are approved. When needed, separately provision each non-bypass service login, map exactly one approved company, and grant only the required tenant-scoped table operations; global tables and reference access require separate review. Verify actual login sessions (not SET ROLE), deny unmapped and cross-company access, and keep privileged admin credentials out of Actions. The owner may approve broader access later by reviewed change.

**Proposed canonical seed scope (not executed):** after v15 commits, seed only the two existing Git records `OWN-BD-ACCESS-ASIA` and `OWN-AE-ACCESS-ASIA-MENA`, preserving id, legal name, country_code, org_type, unit_type, status=unknown, version, steward, source_of_record and verified_at=null from the reviewed registry. Do not infer operations, status or ownership. Leave absent optional fields at schema defaults; keep narrative notes in Git pending an approved attributes mapping. Use a single reviewed transaction with conflict detection (no silent overwrite); verify both rows and reconcile against Git before any scoped mapping. Owner must separately approve seed writes. No general synchronization engine or broader seed is included.

**Gate:** PRs #38–41 merged and post-merge CI passed. Owner reports dispatching the main-only connectivity check, but no workflow_dispatch record was returned for inspected main commit `e5816f4`. Record a successful run URL before declaring integration verified. PHA-70 preparation is in progress; no production SQL, roles, mappings or company rows have been changed. Obtain explicit approval for exact production target, reviewed revision, recovery point and maintenance window before migration.

### Connectivity gate evidence (2026-12-25)

PHA-69 owner screenshot and independently verified [Actions run 51684502239](https://github.com/gferris418/org-intelligence-hub/actions/runs/51684502239) confirm the actual main-only read-only check succeeded on `e71cdf9`; PR #42 merged and validation passed. PHA-71 adds an independent identity layer. Historical pre-cutover notes above remain as dated evidence. Current live production state is in section 18.

## 18. Live production cutover (PHA-70) and documentation reconciliation (PHA-56 / AUD006)

Recorded 2026-12-25 03:54 UTC / 09:54 UTC+6. Cutover facts match the verified observation window of 2026-12-25 ~02:50 UTC / 08:50 UTC+6. The repository tip at that historical observation was `main` @ `ab3c3f1` (PR #56). See `state/current.md` for current evidence. Post-cutover verification was read-only; no synthetic write fixtures were run on production.

### Repository evidence

- `main` @ `ab3c3f1` contains schema v15 and `db/migrations/014-authenticated-tenant-scope.sql`.
- CircleCI native `validate-repository` (`validate`, `validate-sql`, `semantic-pilot`) passed on `main` (`ab3c3f1`, PR #56).

### Live platform state

- Neon production (`org-intelligence-hub`, project `dawn-paper-29377443`, `aws-ap-southeast-1`, Postgres 17.12, branch `main` / `br-wandering-silence-bik1qqw3`, database `neondb`) was upgraded from v13 to **v15** by applying `db/migrations/014-authenticated-tenant-scope.sql` (48 statements in a single transaction).
- Pre-cutover recovery point: reused existing manual snapshot `snap-blue-hat-bix95ttn` (`pha-70-precutover-rehearsal-20261225`, LSN `0/2F15B70`, `2026-12-24 23:08:52 UTC` / `2026-12-25 05:08:52 UTC+6`), which remains intact. Rehearsal branches (`v15-rehearsal-20261225`, `pha-70-restore-rehearsal-20261225`) remain intact pending owner cleanup decision.
- Post-cutover verification: 12/12 forced-RLS tables, 12/12 active `session_user` policies (8 `tenant_isolation` + 4 `tenant_scope`), 4/4 `security_invoker=true` views, `own_companies_status_check` allows `('active', 'inactive', 'planned', 'unknown')` with default `'unknown'`.
- Owner login (`oih_owner`): created in SQL (`NOSUPERUSER`, `NOBYPASSRLS`, `NOCREATEROLE`, `NOCREATEDB`, no `neon_superuser` membership), least-privilege `public` grants (21 relations + 2 sequences), zero grants on `oih_security.login_scope` or `oih_security.owner_logins`, registered in `oih_security.owner_logins`.
- Two-company seed inserted and reconciled against `registry/companies.yaml`: `OWN-BD-ACCESS-ASIA` (Access Asia Limited, `BD`, `status='unknown'`) and `OWN-AE-ACCESS-ASIA-MENA` (AccessAsia MENA FZCO, `AE`, `status='unknown'`). Row counts: `ref_classification_codes` = 7,727, `own_companies` = 2, all other 15 tables = 0.
- PHA-52 / AUD-002: table-by-table compatibility review is recorded in `db/security-remediation.md`. No tenant restriction was removed; remaining controls are intentional defense-in-depth and are locked by `db/tests/tenant-isolation.sql`.

## Contextual identity persistence rehearsal (PHA-88)

Migration [016-contextual-parties.sql](migrations/016-contextual-parties.sql) is an additive **unapplied** v15 extension for the neutral catalogue in `catalog/contextual-parties.json`. It creates a separate private `oih_context` schema, normalized identity nodes, aliases, explicit operating-company mappings, role definitions, assignments and revisions, with temporal queries and legacy reference-only views. A node is one immutable UID, including historical BUY/SUP/OWN aliases; the prefix is not a current role. Same-name units have independent parent-linked UIDs. Functions and role definitions are separate concepts. Each role revision has its own UID, strictly increasing recording timestamp and effective half-open interval. Latest known revision is chosen before filtering; corrections and retractions cannot resurrect prior facts.

Git is still authoritative for identity and catalogue data. This migration deliberately contains no factual backfill, no public/service grants, no legacy rewrites and no live Neon operation. Insert typed nodes in dependency order, then aliases, operating-company scopes, role definitions, assignments and ordered revisions. The first persistence increment treats nodes and assignments as immutable; actual changes to structure/classification and entity equivalence need explicit migration/revision design. There is no authorization inference from business roles. The staging schema is not connected to runtime consumers yet. Production grants and existing RLS compatibility must be reviewed before cutover.

CI loads disposable v15, inserts a synthetic pre-existing row, applies migration 016, inserts a synthetic context node, re-applies the migration, checks both rows survive, then executes [contextual-parties.sql](tests/contextual-parties.sql) (transaction rolled back). Existing tenant regression remains unchanged. Migration is not in the fresh production schema baseline until owner-approved PHA-89 rehearsal/cutover. Do not run these synthetic checks on live Neon. PHA-89 must prepare actual-source mapping, explicit alias/equivalence review, dry-run materialization, recovery plan, permission review and cutover decision.

## PHA-90 — read-only actual-source reconciliation

Run `python scripts/party_context.py --migration-plan --summary` for aggregate candidate counts and a deterministic plan digest, or omit --summary in an authorized private environment to inspect the exact UID/alias rows and review queues. No connection, credentials, SQL or writes occur. Source coverage is checked against exact active ledger locators; no buyer/supplier role or legal identity is inferred. Names/notes from legacy records are not copied. Candidate row order follows dependencies and role revisions are ordered by assignment/sequence. Legacy hierarchy, units, unverified records, same-name collisions and legacy role rows are flagged, not merged or converted. No company scope is treated as an authorization. The export is explicitly review_required and is not an executable migration. Keep output private; never publish candidate evidence or personal information. PHA-89 still requires owner review, actual target FK availability, disposable materialization, source/target parity, recovery and separately approved cutover.

## PHA-91 — actual-source-shaped disposable materialization

The CI SQL job creates a dedicated empty local PostgreSQL database named oih_context_rehearsal, applies v15 and migration 016, then passes the current private Git plan as a quoted JSON value to db/tests/contextual-materialization.sql. The rehearsal uses typed record conversion and dependency-ordered inserts, fixture-only company FK placeholders, bidirectional exact typed row comparisons and count checks, then rolls back and verifies no rows persist. It does not connect to Neon, copy legacy names/notes, confer access, infer business roles or approve equivalences. Plan payload is not logged intentionally; aggregate counts only. This is a test, not a production sync interface. PHA-89 still requires actual source review, live parity and approved target/grants/recovery before production cutover.

### Historical officeholder pilot (PHA-95)

Migration 016 already supports position-scoped role assignments and numbered revisions. The PHA-95 pilot adds five actual-source historical terms to the existing materialization-plan input; the CI rehearsal verifies those rows in disposable Postgres. Source records remain in the canonical Git evidence register, and public person/post labels remain in Git under the current plan's name-omission rule. A queryable Neon evidence/label projection and source-linked assertion tables are still needed for independent database retrieval; do not claim the existing role tables alone constitute the complete knowledge base. A read-only production catalog check on 2026-12-25 found 17 public base tables and two oih_security base tables, no oih_context. No migration was applied to production.

### Migration 017 — canonical knowledge projection (PHA-99 / PHA-95)

Migration `db/migrations/017-knowledge-projection.sql` follows 016 and creates six query-projection tables in `oih_knowledge`: sources, objects, reference_codes, assertions, assertion_revisions and revision_evidence. It does not replace the contextual identity or appointment tables. Object UIDs refer to contextual nodes or registered taxonomy/classification terms; code editions and source UIDs retain their exact Git identities. Source-backed new-model public labels and shared vocabulary are included; legacy names and notes remain excluded. The first scope is the reviewed public-source catalogue, not a general private-person or document corpus.

Run the candidate export without a database connection:

```bash
python scripts/party_context.py --migration-plan --summary
python scripts/intelligence_assertions.py --knowledge-projection --summary
```

Without `--summary` the export contains ordered typed row data, counts, a deterministic digest and the matching contextual plan digest. Keep exports private. Git remains authoritative. The disposable CI rehearsal applies 016 and 017 (017 twice), loads both plans into a transaction, verifies full typed row parity, exact edition-code lookup, maritime and garments mandates, historical officeholder and known-time queries, then rolls back. Do not execute the rehearsal on production.

After a separately approved materialization, example read-only database queries:

```sql
SELECT subject_label, object_label, temporal_status, evidence
FROM oih_knowledge.assertions_as_of('2026-12-26T00:00:00Z','2026-12-25')
WHERE predicate='government_mandate' AND jurisdiction_ref='BD';

SELECT person_name, post_name, valid_from, valid_to, source_url
FROM oih_knowledge.officeholders_as_of(
  (SELECT node_uid FROM oih_context.aliases WHERE alias='POST-BD-MHA-MINISTER'),
  '2021-06-01','2026-12-26T00:00:00Z');
```

The SQL query follows latest-known revision before effective-date/status filtering; unknown effective intervals remain uncertain. This is an initial projection, not an independently editable database master or automatic synchronization service. Still required: actual-source review queues, production reconciliation and separately approved cutover, incremental idempotent refresh, full classification import and text/semantic retrieval. No production migration was applied by this change.

### Migration 018 — initial and incremental canonical materialization (PHA-89)

After 016 and 017, `db/migrations/018-knowledge-materialization.sql` provides `oih_knowledge.materialize_snapshot(context_plan,knowledge_plan)`. The importer consumes both validated candidate plans from the same reviewed Git checkout. In one transaction it checks that existing rows are an exact typed subset of the supplied snapshot, inserts only missing primary keys in dependency order, checks full bidirectional row parity, and returns per-table insertion counts and final totals. Existing row changes or removals fail the entire import; do not silently overwrite, remove, or recreate identities. Append history through Git revisions. Renames, vocabulary retirement or metadata corrections requiring existing row changes need an explicitly reviewed projection change. The two digest strings bind the supplied plan envelopes; SQL does not independently recompute Python's digest, so execute only output from the reviewed generator.

Read-only preparation:

```bash
python scripts/party_context.py --migration-plan --summary
python scripts/intelligence_assertions.py --knowledge-projection --summary
python scripts/intelligence_assertions.py --materialization-sql > /tmp/oih-reviewed-import.sql
```

The generated statement contains the two deterministic plans encoded as base64 JSON (not encryption). Protect it as repository data. No connection or write occurs during export. After approval of the exact target and merged commit, verify the two existing company IDs, take a recovery point in the existing Neon service, and apply 016, 017 and 018 in that order with `psql -X -v ON_ERROR_STOP=1` to the intended database. Run the reviewed generated statement with the same explicit connection (e.g. `psql -X -v ON_ERROR_STOP=1 -f /tmp/oih-reviewed-import.sql`). Use the normal PostgreSQL connection environment, not a secret on the command line. The second identical import must report zero inserts in every table. Check both SQL competency functions and record final counts/digests in Linear. The existing company rows are required foreign-key targets; production import does not create fixture companies. The live read-only preflight on 2026-12-25 confirmed both company IDs match Git. No production migration or write was performed in this proposal.

The disposable SQL rehearsal tests first load, repeat load, a one-record addition, stale and changed snapshots, and rollback. The SQL emitter has a deterministic payload regression. This is an explicit operator-driven import, not an unattended scheduler or automatic reconciliation of legacy identity collisions.

### Verified production cutover — 2026-12-25 (PHA-89)

Owner-approved production cutover from `e2611e28c2344c0d774ef2d488c5c5fdc52fea25` (PR #89; all six CI checks green) on 2026-12-25. Migrations 016–018 and initial materialization committed in one transaction on existing Neon `neondb`, branch `main`. Six contextual and six knowledge tables, 456 projected rows: nodes 105, aliases 105, company scopes 2, role definitions 18, assignments 5, role revisions 5, objects 179, sources 9, reference codes 8, assertions 5, assertion revisions 5, evidence links 10. Identical replay returned zero inserts. The 17 original public and two internal tables remain, with two existing company records and 7,727 existing classification rows unchanged by count. Live query tests: three maritime mandates, two garment mandates (current legal applicability uncertain), Asaduzzaman Khan as Home Minister on 2021-06-01, and zero assertions known in 2020. Preflight WAL LSN `0/3009E78`, native history retention 6 hours. Desktop offline; import plans reconstructed from pinned Git sources with strict equivalent record mapping rather than running the Python exporter directly; SQL confirmed typed row parity against supplied plans. Context digest `87f801751aa8c1b007a1b26a81ba69ba68ed39663168ed23797705c289c0d197`; knowledge digest `91d6035bd6b562e7e2c0523eeb4db681dbcd3cb6b96f3aa199daa519f287fb61`. No automatic scheduler, new grants, or paid services. Legacy review queue: 52 unverified source references and 49 hierarchy reviews; not inferred roles or resolved equivalences.

This is a dated deployment record, superseding earlier pending-cutover statements for migrations 016–018. Git remains canonical for the projected registers. Use the normal reviewed exporter for subsequent collection batches; independent parity with the Python-generated digests still needs a direct run. Keep the PHA-89 legacy reconciliation queue open.

### Incremental live collection — PR #91

PR #91 merged at 4520049128999e219e684a2d51675d19094f1883; all six post-merge CI checks passed. Additive production sync committed 118 new rows (8 nodes, 8 aliases, 49 knowledge objects, 41 codes, 3 sources, 3 assertions, 3 assertion revisions, 3 evidence links); 574 total projected rows. Repeat import zero inserts across all 12 tables. All 1,106 Git UIDs retained. Live lookup verified three new maritime participation claims and 49 codes. Desktop offline: constructed plans from prior live typed rows and exact additive merged Git delta, checked unchanged source/code/assertion/organization baseline against Git; SQL full typed parity against supplied plans. Independent full Python-export parity remains outstanding. Context delta-plan digest ff9aed13efda514ea4c0dc22848e36a31aee251dac78c7508a28f6fb8a2bf9ca, knowledge delta-plan digest faf3021d5bcfedfdbe164c55ac3f9391c8f6a1c5b1ee3ffcf637daca2d1a403b.

The current live reference subset contains 49 code rows in `oih_knowledge.reference_codes`; existing `public.ref_classification_codes` contains the older HS 2022 and ISIC Rev.4 datasets. Do not claim all three newer editions are fully loaded. Full hierarchy staging and reviewed projection of parent relations remain separate work.
