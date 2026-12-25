# Current State

Last updated: 2026-12-25 05:25 UTC / 2026-12-25 11:25 UTC+6
Updated by: Grok (CI validation scripts exploration)
Paper definition version: v0.3

This file is a lean live snapshot. History lives in `state/handoff-log.md` and the Git log.

PHA-56 / AUD006: repository evidence and live platform state are recorded separately below. Do not treat a Git schema version as proof of live Neon state, and do not treat a live observation as a Git merge.

## Summary

`org-intelligence-hub` (private) is the model-agnostic policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3): multi-company, multi-country, multi-sector, domain-neutral. Two own-company identities are recorded in the canonical registry and seeded on live Neon. No opportunities, suppliers, projects, decisions or forecasts exist yet.

## Where things are

- Startup contract: `AGENTS.md`; universal boot prompt: `prompts/bootstrap.md`.
- Frameworks: `frameworks/` (Portable Agent Runtime Kit — five core + four on-demand; ecosystem-only, zero-vendor-memory).
- Policies: `policies/` (including comprehensive `policies/data-governance.md` on this branch). Registry: `registry/`. Registers: `registers/` (including `registers/forecasts/`, the Git home for `FCST-*`).
- Knowledge patterns: `knowledge/patterns/data-lineage-evaluation.md` (lightweight tool comparison, on-demand).
- Database: `db/neon-schema.sql`, `db/README.md`, `db/security-remediation.md`.
- Security reporting: `SECURITY.md`.
- Approval gateway: `runtime/guardrails/approval_gateway.py`, CLI `scripts/approval_gateway.py`.
- AI evaluations (proposed on this branch): `runtime/evals/`, CLI `scripts/run_evals.py`, thresholds `evals/manifest.json`.
- Source-of-truth authority: `catalog/storage-routing.yaml` (`source_of_truth`) and `frameworks/context-and-memory.md` section 5.
- Sync (on this branch): `catalog/sync-manifest.yaml` (status: approved-skeleton) and `scripts/sync_git_to_neon.py` (functional dry-run; production writes disabled).

## Repository evidence

Source: `main` @ `1982085` (merge of PR #59), recorded 2026-12-25 04:35 UTC / 10:35 UTC+6.

- `db/neon-schema.sql` defines schema v15. Existing v13 databases upgrade with `db/migrations/014-authenticated-tenant-scope.sql`.
- Canonical own companies in `registry/companies.yaml`: `OWN-BD-ACCESS-ASIA`, `OWN-AE-ACCESS-ASIA-MENA`.
- Git remains the source of truth for policies, registries, and registers. Git-to-Neon production sync is not enabled (design approved; dry-run only).
- PHA-52 repository review is recorded in `db/security-remediation.md`. Schema v15 tenant restrictions were left unchanged.
- PHA-61 / AUD011 and PHA-62 / AUD012 landed on `main` in PR #58.
- PHA-58 / AUD-008 fail-closed approval gateway landed on `main` in PR #59.
- This branch proposes PHA-59 / AUD-009 executable AI evaluations. Deterministic CI replay is distinct from opt-in live-model evaluation.
- This branch proposes a comprehensive DAMA-aligned data governance policy (`policies/data-governance.md`) that integrates authority, quality dimensions, lineage, security, and continuous improvement under the single-owner model. It includes an explicit lineage approach distinguishing governance lineage from future technical lineage.
- Lightweight data lineage tools evaluation note added at `knowledge/patterns/data-lineage-evaluation.md`.
- Git-to-Neon sync design approved by owner (2026-12-25). Dry-run is functional; production writes remain disabled pending an explicit DEC-*.
- Portable Agent Runtime Kit (`frameworks/`) confirmed as implemented Markdown specifications with composition flow, five core frameworks, and four on-demand frameworks. Ecosystem-only / zero-vendor-memory invariant holds.
- Retrieval Protocol (`frameworks/retrieval-protocol.md`) examined: fixed 5-step order (canonical lookup → repo knowledge → Neon hybrid + RRF → external gap → normalize/dedupe/grade). Embedding metadata discipline and provenance tiers (`verified`/`reported`/`inferred`) enforced. Complements agent-operations and information-science policies.
- Neon hybrid search details (`db/README.md` section 8 + retrieval-protocol Step 3): GIN tsvector (simple config today), trigram, pgvector embeddings. RRF fusion (k=60) of separate FTS and vector lists. Language-aware FTS planned (english vs simple). Flat exact search up to ~20k rows; HNSW later. Embedding metadata discipline on entities/opportunities/intelligence_notes. Optional chunking deferred.
- Reciprocal Rank Fusion math: score(d) = Σ 1/(k + rank_r(d)), k=60. Rank-only fusion that rewards multi-list strength and dampens top-rank dominance. Helper in scripts/score_forecast.py.
- RRF hyperparameter k: default 60 (recommended start). Smaller k rewards single-list top ranks more; larger k flattens and rewards multi-list appearance more. Tune only with labelled evaluation data (nDCG/MRR etc.); record any change in state/current.md.
- Learning-to-rank investigation: current pipeline uses rule-based reranker after RRF (exact ID → dimension → provenance → recency). LTR (pointwise/pairwise/listwise; LambdaMART most practical) is optional later if labelled eval data shows rules are insufficient. Requires owner DEC-* before activation. No LTR model exists yet.
- Linear: PHA-63 (hybrid RAG) and PHA-65 (agent contracts) moved to In Review. PR #62 opened for RRF/LTR/Linear progress notes.
- Identifier ledger updated (registry/identifiers.json) to allocate UIDs for new files (data-governance.md, sync-manifest.yaml, data-lineage-evaluation.md, sync_git_to_neon.py). Local validation now passes; CI re-running.
- CI validation scripts explored: CircleCI is the routine gate (.circleci/config.yml); GitHub Actions is manual fallback. scripts/validate.py runs 19 deterministic checks (YAML/JSON, canonical IDs, schemas, skills, secrets, links, catalogs, taxonomy, relations, capabilities, diagrams, classifications, topology, standards). Followed by unit tests, validate_ids.py check, and run_evals.py. Optional change-scoped SQL and semantic suites. Gitleaks secret scan and pip-audit dependency audit. Fail-closed, hash-pinned, same checks locally and in CI.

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
- Topology safety review and offline validator merged (PR #37).
- Neon verification and rehearsal: isolated Neon v15 rehearsal (PR #38), fail-closed non-main connectivity check (PR #39), and cutover preparation (PR #42).
- Repository hygiene: issue templates (PR #40) and SECURITY.md (PR #41).
- UID, semantic, and standards work: universal identifiers and follow-ups (PRs #43–#51), including nested identities, semantic pilots, and the enterprise standards catalogue.
- Free-first CI scoping merged (PR #52): core checks stay required; SQL and semantic suites run only when relevant; dependency audit is manual.
- Render registered as a free-tier standby runtime (PR #53).
- State and CI cleanup merged (PR #54). Routine validation moved to CircleCI (PR #55, `711369f`).
- PHA-56 / AUD006 documentation reconciliation and verified Neon v15 cutover record merged (PR #56, `ab3c3f1`).
- Step 1 cleanup and PHA-52 / AUD002 tenant-restriction review merged (PR #57, `1999cf9`).
- SECURITY.md, PHA-61 / AUD011 full-history secret scan, and PHA-62 / AUD012 supply-chain pins merged (PR #58, `621c7a1`).
- PHA-58 / AUD-008 fail-closed approval gateway merged (PR #59, `1982085`).
- Earlier changes (PRs #1–#25) are recorded in `state/handoff-log.md`.

## Active work

- PRs #1–#59 are merged into main (tip `1982085`, merge of PR #59).
- PR #62 is open for RRF hyperparameter guidance, LTR investigation, and Linear progress notes. Identifier ledger updated to fix validation failure.
- CircleCI native `validate-repository` is the routine check on this private repository.
- This branch proposes PHA-59 / AUD-009: executable deterministic evaluation replay for prompt injection, confidentiality/tenant isolation, groundedness, and regression thresholds. Offline CI reports `live_model_status: not_executed_in_offline_ci`. Live-model evaluation is opt-in and is not claimed by CI.
- This branch proposes a comprehensive DAMA-aligned data governance policy that integrates authority, data-quality dimensions, lineage, security, architecture, and continuous improvement while preserving single-owner residual control. Includes explicit lineage approach and a supporting evaluation note.
- Git-to-Neon sync design approved by owner. Functional dry-run implemented; production writes remain disabled.
- PHA-69 / PHA-70: production Neon is live at schema v15, with `oih_owner` registered and the two-company seed applied. Rehearsal branches and snapshot `snap-blue-hat-bix95ttn` remain pending owner cleanup decision.
- PHA-56 / AUD006: this snapshot records repository evidence and live platform state separately.
- PHA-52 / AUD-002: compatibility review found no redundant tenant restriction that can be removed without changing v15 behavior. Evidence is in `db/security-remediation.md`.
- PHA-71–#78: permanent UID ledger is in place. Semantic compatibility pilots and dependency audit landed in PRs #43–#49.
- PHA-79 / PHA-80: enterprise standards reference matrix and proposed catalogue merged in PRs #50–#51. Standards are not activated.
- PHA-82: free-first CI scoping merged in PR #52.
- PHA-83: Render standby registration merged in PR #53. No Render resource was provisioned.
- Platform-managed single-owner access remains authoritative.
- Linear: PHA-63 and PHA-65 moved to In Review with PR #62 open.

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

1. Keep CircleCI `validate-repository` as the routine check on pushes and pull requests. Disable Codespaces prebuilds in repository settings if they are still enabled.
2. Owner review of PR #62 (RRF/LTR/Linear progress) and the PHA-59 evaluation-runner pull request. Live-model evaluation stays opt-in until an adapter is configured.
3. Owner review of the comprehensive data governance policy and lineage evaluation note on this branch.
4. Focus on real operational value: verify the 6 seeded buyers and 4 products and record 3–5 real OPP-* pursuits and suppliers. Production Git-to-Neon writes only after an explicit DEC-*.
