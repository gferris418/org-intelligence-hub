# Current State

Last updated: 2026-12-25 05:37 UTC / 2026-12-25 11:37 UTC+6
Updated by: Grok (Bangladesh government hierarchy pack)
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

Source: branch `knowledge/bd-government-hierarchy` (from `main` @ `d722379`).

- New domain pack `knowledge/domains/bangladesh-government-structure.md` (Pack ID: `bd-government-structure`) added with hierarchical overview of Bangladesh ministries, divisions, and key agencies (sourced from Rules of Business / official portals as of 2026-12-25). Indexed in `knowledge/domains/README.md`.
- Existing maritime pack unchanged. Canonical buyer IDs remain limited to the seeded set; new ministries should be proposed via PR if needed for opportunity tracking.
- Git remains the source of truth for knowledge packs. Neon production writes remain disabled.
- Identifier ledger will need an update for the new file before merge (CI will enforce).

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
- Branch `registry/bd-gov-complete-list`: expanded `registry/buyers.yaml` with 36 ministries + 8 key departments/divisions (total 50 buyers). Status: proposed. Source: Rules of Business Schedule I / e-procure Department Tree (captured 2026-12-25). Universal identities allocated. Domain pack updated with canonical ID table.

## Active work

- Branch `knowledge/bd-government-hierarchy` proposes the Bangladesh government structure domain pack.
- CircleCI `validate-repository` is the routine check.
- Git-to-Neon production writes remain disabled pending an explicit DEC-*.

## Next steps

1. Open PR for the domain pack; update identifier ledger if CI requires it.
2. Owner review and activation decision for the pack.
3. Propose additional `ENT-BUY-BD-*` entries for priority ministries if operational tracking is needed.
