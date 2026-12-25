# Current State

Last updated: 2026-12-25 (UTC)
Updated by: Grok (CircleCI routine validation)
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
- Topology safety review and offline validator merged (PR #37).
- Neon verification and rehearsal: isolated Neon v15 rehearsal (PR #38), fail-closed non-main connectivity check (PR #39), and cutover preparation (PR #42).
- Repository hygiene: issue templates (PR #40) and SECURITY.md (PR #41).
- UID, semantic, and standards work: universal identifiers and follow-ups (PRs #43–#51), including nested identities, semantic pilots, and the enterprise standards catalogue.
- Free-first CI scoping merged (PR #52): core checks stay required; SQL and semantic suites run only when relevant; dependency audit is manual.
- Render registered as a free-tier standby runtime (PR #53).
- Earlier changes (PRs #1–#25) are recorded in `state/handoff-log.md`.

## Active work

- PRs #1–#54 are merged into main (tip 7ac8348, merge of PR #54).
- CircleCI routine validation is proposed on branch `cursor/circleci-validate-1796`. The CircleCI project for `gferris418/org-intelligence-hub` was not visible to the signed-in CircleCI user on 2026-12-25, so the owner still needs to follow the repository in CircleCI.
- PHA-69 / PHA-70: isolated Neon v15 rehearsal passed. Production remains owner-reported v13. Production cutover, non-BYPASSRLS owner login, and the two-company seed are not authorized (PHA-70).
- PHA-71–#78: permanent UID ledger is in place (771 UIDs after the CircleCI file, folder, and platform allocations). Semantic compatibility pilots and dependency audit landed in PRs #43–#49.
- PHA-79 / PHA-80: enterprise standards reference matrix and proposed catalogue merged in PRs #50–#51. Standards are not activated.
- PHA-82: free-first CI scoping merged in PR #52. Duplicate feature-branch push runs were already removed.
- Routine CI is moving to CircleCI because GitHub Actions private-repository quota is exhausted. `.github/workflows/validate.yml` is limited to `workflow_dispatch`.
- PHA-83: Render standby registration merged in PR #53. No Render resource was provisioned.
- PR #53 passed pull-request CI (run 51695947333) before merge. Post-merge main run 51697008773 and Codespaces prebuild 51697008174 both failed immediately, with no steps recorded. This is consistent with GitHub Free Actions/Codespaces quota exhaustion from Codespaces prebuilds.
- Later Validate repository runs 51702268611 (PR #54) and 51702306890 (main after PR #54) also failed in a few seconds with no recorded steps.
- Platform-managed single-owner access remains authoritative. Production v15 deployment is not authorized.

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

1. Follow this private repository in CircleCI so `.circleci/config.yml` runs on pushes and pull requests. Disable Codespaces prebuilds in repository settings.
2. Hard freeze further meta-architecture, UID expansion, standards catalogues, semantic pilots, and standby platform registrations.
3. Focus on real operational value: either execute the owner-approved Neon v13 to v15 cutover (PHA-70: non-BYPASSRLS owner login and two-company seed), or verify the 6 seeded buyers and 4 products and record 3–5 real OPP-* pursuits and suppliers.
