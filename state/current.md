# Current State

Last updated: 2026-12-25 05:35 UTC / 2026-12-25 11:35 UTC+6
Updated by: Grok (post-merge status recheck)
Paper definition version: v0.3

This file is a lean live snapshot. History lives in `state/handoff-log.md` and the Git log.

PHA-56 / AUD006: repository evidence and live platform state are recorded separately below. Do not treat a Git schema version as proof of live Neon state, and do not treat a live observation as a Git merge.

## Summary

`org-intelligence-hub` (private) is the model-agnostic policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3): multi-company, multi-country, multi-sector, domain-neutral. Two own-company identities are recorded in the canonical registry and seeded on live Neon. No opportunities, suppliers, projects, decisions or forecasts exist yet.

## Where things are

- Startup contract: `AGENTS.md`; universal boot prompt: `prompts/bootstrap.md`.
- Frameworks: `frameworks/` (Portable Agent Runtime Kit — five core + four on-demand; ecosystem-only, zero-vendor-memory).
- Policies: `policies/` (including comprehensive `policies/data-governance.md`). Registry: `registry/`. Registers: `registers/` (including `registers/forecasts/`, the Git home for `FCST-*`).
- Knowledge patterns: `knowledge/patterns/data-lineage-evaluation.md` (lightweight tool comparison, on-demand).
- Database: `db/neon-schema.sql`, `db/README.md`, `db/security-remediation.md`.
- Security reporting: `SECURITY.md`.
- Approval gateway: `runtime/guardrails/approval_gateway.py`, CLI `scripts/approval_gateway.py`.
- AI evaluations: `runtime/evals/`, CLI `scripts/run_evals.py`, thresholds `evals/manifest.json`.
- Source-of-truth authority: `catalog/storage-routing.yaml` (`source_of_truth`) and `frameworks/context-and-memory.md` section 5.
- Sync: `catalog/sync-manifest.yaml` (status: approved-skeleton) and `scripts/sync_git_to_neon.py` (functional dry-run; production writes disabled).

## Repository evidence

Source: `main` @ `27ae0aa` (merge of PR #63), recorded 2026-12-25 05:35 UTC / 11:35 UTC+6.

- `db/neon-schema.sql` defines schema v15. Existing v13 databases upgrade with `db/migrations/014-authenticated-tenant-scope.sql`.
- Canonical own companies in `registry/companies.yaml`: `OWN-BD-ACCESS-ASIA`, `OWN-AE-ACCESS-ASIA-MENA`.
- Git remains the source of truth for policies, registries, and registers. Git-to-Neon production sync is not enabled (design approved; dry-run only).
- PHA-52 repository review is recorded in `db/security-remediation.md`. Schema v15 tenant restrictions were left unchanged.
- PHA-61 / AUD011 and PHA-62 / AUD012 landed on `main` in PR #58.
- PHA-58 / AUD-008 fail-closed approval gateway landed on `main` in PR #59.
- PHA-59 / AUD-009 executable AI evaluations are on `main`. Deterministic CI replay is distinct from opt-in live-model evaluation.
- Comprehensive DAMA-aligned data governance policy (`policies/data-governance.md`) is on `main`. It integrates authority, quality dimensions, lineage, security, and continuous improvement under the single-owner model. Includes an explicit lineage approach distinguishing governance lineage from future technical lineage.
- Lightweight data lineage tools evaluation note at `knowledge/patterns/data-lineage-evaluation.md`.
- Git-to-Neon sync design approved by owner (2026-12-25). Dry-run is functional; production writes remain disabled pending an explicit DEC-*.
- Portable Agent Runtime Kit (`frameworks/`) confirmed as implemented Markdown specifications with composition flow, five core frameworks, and four on-demand frameworks. Ecosystem-only / zero-vendor-memory invariant holds.
- Retrieval Protocol (`frameworks/retrieval-protocol.md`): fixed 5-step order (canonical lookup → repo knowledge → Neon hybrid + RRF → external gap → normalize/dedupe/grade). Embedding metadata discipline and provenance tiers (`verified`/`reported`/`inferred`) enforced.
- Neon hybrid search (`db/README.md` section 8 + retrieval-protocol Step 3): GIN tsvector (simple config today), trigram, pgvector embeddings. RRF fusion (k=60) of separate FTS and vector lists. Language-aware FTS planned (english vs simple). Flat exact search up to ~20k rows; HNSW later.
- Reciprocal Rank Fusion math: score(d) = Σ 1/(k + rank_r(d)), k=60. Helper in scripts/score_forecast.py.
- RRF hyperparameter k: default 60. Tune only with labelled evaluation data; record any change in state/current.md.
- Learning-to-rank investigation: current pipeline uses rule-based reranker after RRF. LTR (LambdaMART recommended) is optional later if labelled eval data shows rules are insufficient. Requires owner DEC-* before activation. No LTR model exists yet.
- Identifier ledger is current. UIDs allocated for data-governance and sync files (PRs #63 and #64).
- CI: CircleCI `validate-repository` is the routine gate. All recent PRs merged after green checks.

## Live platform state

Independently re-checked read-only on 2026-12-25 03:54 UTC / 09:54 UTC+6 against Neon project `org-intelligence-hub` (`dawn-paper-29377443`). Cutover facts below match the verified observation window of 2026-12-25 ~02:50 UTC / 08:50 UTC+6. No synthetic write fixtures were run on production.

- **Neon production:** region `aws-ap-southeast-1`, Postgres 17.12, branch `main` / `br-wandering-silence-bik1qqw3`, database `neondb`. Upgraded from v13 to **v15** by applying `db/migrations/014-authenticated-tenant-scope.sql` (48 statements in a single transaction).
- **Pre-cutover recovery point:** manual snapshot `snap-blue-hat-bix95ttn` (`pha-70-precutover-rehearsal-20261225`, LSN `0/2F15B70`, `2026-12-24 23:08:52 UTC` / `2026-12-25 05:08:52 UTC+6`) remains intact. Rehearsal branches `v15-rehearsal-20261225` and `pha-70-restore-rehearsal-20261225` remain intact pending owner cleanup decision.
- **Post-cutover verification:** 12/12 forced-RLS tables, 12/12 active `session_user` policies (8 `tenant_isolation` + 4 `tenant_scope`), 4/4 `security_invoker=true` views, `own_companies_status_check` allows `('active', 'inactive', 'planned', 'unknown')` with default `'unknown'`. Shared/reference tables remain without RLS.
- **Owner login (`oih_owner`):** `NOSUPERUSER`, `NOBYPASSRLS`, `NOCREATEROLE`, `NOCREATEDB`, no `neon_superuser` membership; least-privilege `public` grants (21 relations + 2 sequences); zero grants on `oih_security.login_scope` or `oih_security.owner_logins`; registered in `oih_security.owner_logins`. Role created 2026-12-25 02:49:07 UTC / 08:49:07 UTC+6.
- **Two-company seed:** `OWN-BD-ACCESS-ASIA` (Access Asia Limited, `BD`, `status='unknown'`) and `OWN-AE-ACCESS-ASIA-MENA` (AccessAsia MENA FZCO, `AE`, `status='unknown'`), reconciled against `registry/companies.yaml`. Row counts: `ref_classification_codes` = 7,727, `own_companies` = 2, all other 15 public tables = 0.

## Confirmed decisions

| Decision | Choice | Date |
|---|---|---|
| Primary structured database | Neon (Serverless Postgres + pgvector); live production schema v15 | 2026-12-25 |
| Source of truth | Git for policies, registries, and registers; Neon for intelligence notes corpus, temporal events, indicators, telemetry | 2026-12-24 |
| Change workflow | Branch + pull request for every change; no direct pushes to `main` | 2026-12-24 |
| Context | Ecosystem-only; no reliance on assistant memory or chat history | 2026-12-24 |
| Assistant division of labor | ChatGPT and other AI assistants execute development work; Grok performs post-merge review after every PR merge (to conserve Grok usage) | 2026-12-25 |
| Git-to-Neon sync design | Approved (skeleton + functional dry-run); production writes still require separate DEC-* | 2026-12-25 |

## Seeded registry entries

- Buyers: `ENT-BUY-BD-NAVY`, `ENT-BUY-BD-BCG`, `ENT-BUY-BD-MOS`, `ENT-BUY-BD-MOD`, `ENT-BUY-BD-MHA`, `ENT-BUY-BD-DGDP`
- Products: `PRD-MAR-COASTAL-RADAR`, `PRD-MAR-VTS`, `PRD-SEC-BORDER-SURV`, `PRD-DEF-COMMS`
- Own companies: `OWN-BD-ACCESS-ASIA`, `OWN-AE-ACCESS-ASIA-MENA` (owner-confirmed onboarding; current standing unverified; live Neon seed uses `status='unknown'`). Suppliers and projects: none.

## Recent changes

- PR #62: RRF hyperparameter guidance, LTR investigation, Linear progress notes, data-governance policy, lineage evaluation, sync skeleton (merged).
- PR #63: Identifier ledger update for new files (merged).
- PR #64: CircleCI-generated identity registration (merged).
- Earlier changes (PRs #1–#61) are recorded in `state/handoff-log.md`.

## Active work

- No open pull requests.
- CircleCI native `validate-repository` is the routine check.
- PHA-63 (hybrid RAG) and PHA-65 (agent contracts) remain In Review in Linear; specification notes are on `main`.
- Git-to-Neon production writes remain disabled pending an explicit DEC-*.
- PHA-69 / PHA-70: production Neon is live at schema v15. Rehearsal branches and snapshot remain pending owner cleanup decision.
- Platform-managed single-owner access remains authoritative.

## Open questions / next decisions

1. Enrich the two own-company entries when updated evidence arrives; verify current standing, activities, ownership and operating territories before activating domain packs. Verify seeded buyers and products next.
2. Owner manages Neon credentials natively; never store credentials in Git. Git-to-Neon production sync remains disabled (design approved; dry-run functional).
3. Owner decision on cleanup of rehearsal branches `v15-rehearsal-20261225` and `pha-70-restore-rehearsal-20261225`, and retention of snapshot `snap-blue-hat-bix95ttn`.
4. Define which Microsoft 365 mailboxes participate in automated email sync.
5. Confirm the AI CEO advisor's top 3 priorities and risk boundaries (`personas/ceo-advisor.md`).
6. Confirm or adjust the provisional scoring weights (`policies/scoring-rubric.md`).
7. Choose initial overnight subscription sources (`catalog/subscriptions.yaml`).
8. Decide whether and when to deploy an MCP server.
9. Optional: GitHub Pro for hard branch protection on `main`.

## Next steps

1. Keep CircleCI `validate-repository` as the routine check.
2. Owner review of the comprehensive data governance policy and lineage evaluation note now on `main`.
3. Focus on real operational value: verify the 6 seeded buyers and 4 products and record 3–5 real OPP-* pursuits and suppliers. Production Git-to-Neon writes only after an explicit DEC-*.
