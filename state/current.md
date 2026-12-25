# Current State

Last updated: 2026-12-25 (Asia/Dhaka)
Updated by: ChatGPT (PHA-87 contextual registry proposal)
Paper definition version: v0.3

This file is a lean live snapshot. History lives in `state/handoff-log.md` and the Git log.

PHA-56 / AUD006: repository evidence and live platform state are recorded separately below. Do not treat a Git schema version as proof of live Neon state, and do not treat a live observation as a Git merge.

## Summary

`org-intelligence-hub` (private) is the model-agnostic policy and context hub for the AI Intelligence & Opportunity System (Paper Definition v0.3): multi-company, multi-country, multi-sector, domain-neutral. Two own-company identities are recorded in the canonical registry and seeded on live Neon. No opportunities, suppliers, projects, decisions or forecasts exist yet.

## Where things are

- Startup contract: `AGENTS.md`; universal boot prompt: `prompts/bootstrap.md`.
- Frameworks: `frameworks/` (Portable Agent Runtime Kit — five core + four on-demand; ecosystem-only, zero-vendor-memory).
- Policies: `policies/` (including comprehensive `policies/data-governance.md`). Registry: `registry/`. Registers: `registers/` (including `registers/forecasts/`, the Git home for `FCST-*`).
- Knowledge: domain packs under `knowledge/domains/` (including new `bangladesh-government-structure.md`).
- Database: `db/neon-schema.sql`, `db/README.md`, `db/security-remediation.md`.
- Security reporting: `SECURITY.md`.
- Approval gateway: `runtime/guardrails/approval_gateway.py`, CLI `scripts/approval_gateway.py`.
- AI evaluations: `runtime/evals/`, CLI `scripts/run_evals.py`, thresholds `evals/manifest.json`.
- Source-of-truth authority: `catalog/storage-routing.yaml` (`source_of_truth`) and `frameworks/context-and-memory.md` section 5.
- Sync: `catalog/sync-manifest.yaml` (status: approved-skeleton) and `scripts/sync_git_to_neon.py` (functional dry-run; production writes disabled).

## Repository evidence

Source: main @ `956d0aa`; PRs #66–#71 merged, PHA-84 repaired and PHA-85 pilot merged.

- New domain pack `knowledge/domains/bangladesh-government-structure.md` (Pack ID: `bd-government-structure`) added with hierarchical overview of Bangladesh ministries, divisions, and key agencies (sourced from Rules of Business / official portals as of 2026-12-25). Indexed in `knowledge/domains/README.md`.
- Existing maritime pack unchanged. Canonical buyer registry now contains 50 entries (6 seeded, 44 unverified candidates on this repair branch).
- Git remains the source of truth for knowledge packs. Neon production writes remain disabled.
- Existing 882 UIDs retained; PHA-84 proposes 48 additional TAX UIDs.

## Live platform state

Independently re-checked read-only on 2026-12-25 03:54 UTC / 09:54 UTC+6 against Neon project `org-intelligence-hub` (`dawn-paper-29377443`). Cutover facts below match the verified observation window of 2026-12-25 ~02:50 UTC / 08:50 UTC+6. No synthetic write fixtures were run on production.

- **Neon production:** region `aws-ap-southeast-1`, Postgres 17.12, branch `main` / `br-wandering-silence-bik1qqw3`, database `neondb`. Schema v15. Two own-company rows seeded (`status='unknown'`). All other public tables empty.

## Confirmed decisions

| Decision | Choice | Date |
|---|---|---|
| Primary structured database | Neon (Serverless Postgres + pgvector); live production schema v15 | 2026-12-25 |
| Source of truth | Git for policies, registries, and registers; Neon for intelligence notes corpus, temporal events, indicators, telemetry | 2026-12-24 |
| Change workflow | Branch + pull request for every change; no direct pushes to `main` | 2026-12-24 |
| Context | Ecosystem-only; no reliance on assistant memory or chat history | 2026-12-24 |
| Git-to-Neon sync design | Approved (skeleton + functional dry-run); production writes still require separate DEC-* | 2026-12-25 |

## Seeded registry entries

- Buyers: `ENT-BUY-BD-NAVY`, `ENT-BUY-BD-BCG`, `ENT-BUY-BD-MOS`, `ENT-BUY-BD-MOD`, `ENT-BUY-BD-MHA`, `ENT-BUY-BD-DGDP`
- Products: `PRD-MAR-COASTAL-RADAR`, `PRD-MAR-VTS`, `PRD-SEC-BORDER-SURV`, `PRD-DEF-COMMS`
- Own companies: `OWN-BD-ACCESS-ASIA`, `OWN-AE-ACCESS-ASIA-MENA`


## Recent changes
- Branch `registry/bd-gov-complete-list`: expanded `registry/buyers.yaml` with 36 ministries + 8 key departments/divisions (total 50 buyers). Status: candidate (unverified) on repair branch. Source: Rules of Business Schedule I / e-procure Department Tree (captured 2026-12-25). Universal identities allocated. Domain pack updated with canonical ID table.

## Active work

- PRs #66 and #67 merged. PHA-84 repairs invalid candidate status and missing taxonomy slugs. PRs #68/#69 remain open with failing validate checks.
- CircleCI `validate-repository` is the routine check.
- Git-to-Neon production writes remain disabled pending an explicit DEC-*.

## Next steps

1. Review PHA-84 repair and verify full CircleCI before merge; then rebase/revalidate PRs #68 and #69.
2. Verify candidate buyer records against authoritative sources and review provisional taxonomy terms before operational reliance.
3. Continue PHA-81, PHA-63/PHA-65, and PHA-57 with evidence-backed implementation; no automatic production writes.

## PHA-84 validation repair

Live main and both open PRs reported CircleCI validate failure. Record comparison reproduced 132 invalid field values (44 unsupported statuses; 88 missing controlled tags); after repair, focused field comparison returns zero. Added 29 sector and 19 domain concepts as provisional, no external crosswalk assertion; no existing IDs changed. Full CircleCI and allocator validation pending; exact failed job logs not available through connector. No buyer promoted to verified; no production changes.

## PR #68 — data quality verification proposal

ISO 8000-informed local workflow and traceability dimension retained; clarified reference-only publication metadata for Parts 8, 61 and 63, with no clause-level conformity or certification assertion. This branch incorporates PHA-84 repair and preserves its state snapshot. Merge order: #70, then #68, then #69; full CI required for each. No new dependency or runtime change.

## PR #69 — lineage evaluation proposal

Preserves PHA-84 and PR #68 state; source-backed capability review of OpenLineage/Marquez, OpenMetadata, DataHub and SQLLineage. Removed unsupported market dominance/release cadence assertions. No adoption, new service or dependency. Merge order #70 → #68 → #69; owner review and green CI required.

## PHA-85 — contextual party and organization architecture proposal

Main 09082e3 includes PRs #70, #68 and #69; 930 existing UIDs. Owner identified role-coded identities, shared department names and AI role/instance conflation. Proposed neutral architecture in master-entity-registry section 0, with read-only compatibility index and synthetic contextual assignment pilot. Local focused tests: RED import failure before implementation, GREEN 10/10. Four additive physical/logical script UIDs (934 proposed), no business identity rekey, no actual department or role assertion, no production SQL, no new dependencies. Legacy registries/schema remain authoritative until reviewed migration. Full CI pending. Next: neutral identity authority and scoped bitemporal assignments, reviewed equivalence and SQL migration rehearsal.

## PHA-87 — durable contextual registry proposal

Main 956d0aa verified six green CircleCI checks; PHA-85 merged. PHA-86 In Progress; PHA-87/88/89 Urgent. Added JSON Schema and role-neutral catalogue, 10 function definitions, 17 role definitions, empty factual collections, revision-aware as-of query and historical record guard. Tests-first commit d7dd6e4 CircleCI validate failed; implementation CI pending. 30 proposed new UIDs; all 934 prior rows preserved (964 total). No production change, new dependency, inferred role or duplicate organization. Remaining: SQL persistence, real-source reconciliation, compatibility and migration rehearsal.

## PHA-88 — additive PostgreSQL persistence proposal

PHA-87 PR #72 six CircleCI checks passed; owner merge pending. PHA-88 stacked branch contains SQL tests-first commit 3156fab whose validate-sql check failed; exact log unavailable. Add migration 016, six relational tables, two views, private staging schema, typed references and revision-aware SQL query. Disposable CI tests reapply migration with synthetic existing records and roll back role fixture. 12 new physical/logical/SQL UIDs versus PHA-87 (976 total); existing 964 unchanged. Live Neon v15 untouched, no factual backfill or new grants. SQL green check pending. PHA-89 actual-source rehearsal and owner cutover decision outstanding.

## PHA-90 — source reconciliation plan proposal

PHA-87 and PHA-88 PRs #72/#73 all six checks passed. PHA-90 adds deterministic source/UID reconciliation and ordered candidate records, review queues and aggregate digest, wired to CI. No new IDs/files, factual role inference, SQL execution or live changes. Tests-first commit 9632844; implementation CI pending. PHA-89 remains open for disposable actual-source materialization and owner-approved cutover.

## PHA-91 — actual-source-shaped materialization proposal

PR #74 six CI checks passed; 82 candidate nodes from 52 legacy organization records, 3 agent definitions and 27 role/function concepts, 82 exact aliases; no actual assignments. Added local disposable SQL materialization, typed row parity and rollback verification to existing CI; one additional test-file UID (977 proposed). Full CI pending. Production v15 unchanged. No live role inference, grant or new service. PHA-89 actual-source review and cutover remain open.

## PHA-92/93 — metadata-driven intelligence requirements

Owner clarified four competency questions on maritime participants, current port authority professionals, garments-industry public mandates and historical ministerial appointments. PHA-92 urgent; PHA-93/94/95 urgent, PHA-96 high. Proposed policy application profile and intake/retrieval acceptance criteria using existing UID/role/taxonomy architecture; no factual records, schema changes or production writes. PHA-93 machine-readable profile/validation, PHA-94 assertions, PHA-95 query tests and PHA-96 pilot remain open. Identity PRs #72–#75 verified green before this proposal; merge sequence remains owner-controlled.

## PHA-97 — metadata intake validator proposal

Main 7fd1526 includes PRs #72–76; six CI checks green, 977 existing UIDs. PHA-93 auto-closed on policy merge; PHA-97 explicitly tracks executable profile. Implemented transient JSON Schema v1 and read-only UID/taxonomy-linked intake validator, seven focused synthetic tests (local missing-validator failures then 7/7 passing on equivalent code). Six new physical/logical UIDs; 983 proposed, all prior allocations unchanged. Full CI pending. No production writes, factual backfill or additional dependency. PHA-94/95/96 remain outstanding.

## PHA-94 — typed intelligence intake proposal

PR #77 merged to main 6a5d9dc; post-merge core CI failed, AI-evals/dependency-audit/secret-scan passed. PHA-98 urgent CI repair tracked separately; exact job output unavailable. PHA-94 first increment adds typed assertion intake validation and two provisional taxonomy concepts, nine local synthetic tests (missing validator failures then 9/9 passed on equivalent implementation), six additive UIDs (989 proposed). Full CI pending. Persistent versioned assertions, external codes, real-source data and competency retrieval remain open. No production changes or extra dependencies.

PHA-98: reproduced missing optional date-time validation locally; PR #79 proposes explicit standard-library date/timestamp format checking without changing dependencies. This branch includes the same repair plus a malformed qualifier regression. Focused typed tests 10/10 passed and independent timestamp checker regression passed. CI still required; merge #79 before #78. No production changes.
