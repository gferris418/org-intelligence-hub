# Current State

Last updated: 2026-12-25 (Asia/Dhaka)
Updated by: ChatGPT (PHA-99 / data collection priority)
Paper definition version: v0.3

This is the canonical current operational snapshot. Historical evidence lives in `state/handoff-log.md` and Git history; live task status lives in Linear. The repository revision below is an observed baseline, not a claim about the current HEAD of this file.

## Summary

`org-intelligence-hub` is the private, model-agnostic policy and context hub for the AI Intelligence & Opportunity System: multi-company, multi-country, multi-sector and domain-neutral. Keep identity separate from contextual roles, and distinguish evidence-bearing assertions from classification tags. See `AGENTS.md` for startup.

## Repository evidence

Observed main baseline: `4520049128999e219e684a2d51675d19094f1883` (PR #91 merged). All six post-merge CI checks passed. [Workflow evidence](https://app.circleci.com/workflow/fd07a4f6-efca-41a8-929e-baefc81a8bc6).

- Git contains the role-neutral contextual catalogue, revision-aware role assignments, additive migration 016, deterministic source reconciliation and disposable materialization rehearsal (PRs #72–#75). Legacy identities and existing UIDs are preserved. Actual-source review remains outstanding; owner-approved initial production cutover completed.
- The metadata application profile, ledger-linked intake checks and typed assertions for sector participation, government mandates and appointments are merged (PRs #76–#78). PHA-98 deterministic timestamp repair (PR #79) is merged.
- The identifier ledger contains 1,106 entries at the observed baseline, all previous allocations preserved.
- PR #80 restricts the approval gateway to simulation, rejects asymmetric scope and external executors, and labels simulated outcomes. Caller-supplied approvals are not authenticated. No live execution authorization follows from an allow result.
- Deterministic AI replay is implemented in CI; live-model evidence is not implied by an offline pass.

## Live platform state

Previously verified cutover: Neon production schema v15, 2026-12-25 03:54 UTC / 09:54 Asia/Dhaka. Project `dawn-paper-29377443`, branch `br-wandering-silence-bik1qqw3`, database `neondb`, region `aws-ap-southeast-1`, PostgreSQL 17.12. Two own-company seed rows and 7,727 classification rows were recorded at cutover; all other public tables were empty then. See `db/README.md` section 18 for dated evidence.

Read-only catalog reinspection on 2026-12-25 confirmed PostgreSQL 17.12, 12 forced-RLS tables, 12 public policies, four invoker views and five shared tables without RLS. The application owner login has no superuser, bypass-RLS, role-creation or database-creation privilege, no role memberships and no direct CRUD privileges on internal mapping tables. Broad public CRUD remains available to the owner login. Inspection used the administrative connection; actual service-client privilege segregation and scoped access remain unverified (PHA-102). No production writes were made.

Owner-approved production cutover from `e2611e28c2344c0d774ef2d488c5c5fdc52fea25` (PR #89; all six CI checks green) on 2026-12-25. Migrations 016–018 and initial materialization committed in one transaction on existing Neon `neondb`, branch `main`. Six contextual and six knowledge tables, 456 projected rows: nodes 105, aliases 105, company scopes 2, role definitions 18, assignments 5, role revisions 5, objects 179, sources 9, reference codes 8, assertions 5, assertion revisions 5, evidence links 10. Identical replay returned zero inserts. The 17 original public and two internal tables remain, with two existing company records and 7,727 existing classification rows unchanged by count. Live query tests: three maritime mandates, two garment mandates (current legal applicability uncertain), Asaduzzaman Khan as Home Minister on 2021-06-01, and zero assertions known in 2020. Preflight WAL LSN `0/3009E78`, native history retention 6 hours. Desktop offline; import plans reconstructed from pinned Git sources with strict equivalent record mapping rather than running the Python exporter directly; SQL confirmed typed row parity against supplied plans. Context digest `87f801751aa8c1b007a1b26a81ba69ba68ed39663168ed23797705c289c0d197`; knowledge digest `91d6035bd6b562e7e2c0523eeb4db681dbcd3cb6b96f3aa199daa519f287fb61`. No automatic scheduler, new grants, or paid services. Legacy review queue: 52 unverified source references and 49 hierarchy reviews; not inferred roles or resolved equivalences.


PR #91 merged at 4520049128999e219e684a2d51675d19094f1883; all six post-merge CI checks passed. Additive production sync committed 118 new rows (8 nodes, 8 aliases, 49 knowledge objects, 41 codes, 3 sources, 3 assertions, 3 assertion revisions, 3 evidence links); 574 total projected rows. Repeat import zero inserts across all 12 tables. All 1,106 Git UIDs retained. Live lookup verified three new maritime participation claims and 49 codes. Desktop offline: constructed plans from prior live typed rows and exact additive merged Git delta, checked unchanged source/code/assertion/organization baseline against Git; SQL full typed parity against supplied plans. Independent full Python-export parity remains outstanding. Context delta-plan digest ff9aed13efda514ea4c0dc22848e36a31aee251dac78c7508a28f6fb8a2bf9ca, knowledge delta-plan digest faf3021d5bcfedfdbe164c55ac3f9391c8f6a1c5b1ee3ffcf637daca2d1a403b.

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
- Identity remains immutable; business roles and classifications are contextual and time-bounded. Initial production cutover was explicitly approved and completed. Subsequent imports use reviewed Git snapshots; existing records are not overwritten.

## Active work and next steps

- Proposed architecture alignment: retain the Semantic Backbone as the shared identity, evidence, temporal and context architecture; use the end-to-end acceptance scenario in `catalog/ai-runtime-roadmap.md`. Existing work packages remain the implementation authority; no operational readiness inferred. Reconcile substantive concepts and tested changes with existing Linear work.

- PHA-104/107: Three portable engineering playbook adaptations merged in PR #95 (secret-scan-and-rotation, improve-codebase, pr-reviewer) after review. Source attribution, capability registration and nine additive asset UIDs registered. `CLAUDE.md` remains a pointer to `AGENTS.md`. The merged skills are available; no live agent execution, new provider, or changes to approval authority.

- Urgent: PHA-86/89 — canonical entity reconciliation and source enrichment; initial production cutover completed.
- Urgent: PHA-99 — public-source assertion persistence and edition-specific classification references. PR #85 merged the first three port authorities, three mandates and four evidence sources. PR #86 merged three edition references, eight selected code records, exact lookup and typed predicates; full reference hierarchies remain outstanding. Migration 017 and deterministic public knowledge export merged in PR #88; disposable SQL parity and competency queries passed. Migration 018 merged and deployed; initial/repeat imports verified in live Neon. PR #91 merged and materialized the three top-level classification spines (49 total reviewed code records). Bulk source staging proposed; complete authoritative source files and persistent parent hierarchy remain outstanding.
- Urgent: PHA-95 — full temporal and evidence-grounded competency queries, including canonical post and appointment history; assertion query merged; historical public officeholder query and five sourced appointment terms merged in PR #87; SQL projection merged in PR #88 and live competency queries passed.
- Urgent: PHA-96 — public-source Bangladesh maritime and garments intelligence pilot; first port authority batch merged. PR #86 merged two garments agencies and scoped registration/inspection mandates; PHA-95 merged selected historical Home Affairs ministerial terms. Expanded maritime directory batch and three participation assertions merged and materialized; port positions and broader garments coverage remain next.
- Deferred at owner direction: PHA-100/53/102/103 additional security and release-control work. Existing controls remain; focus on canonical data and knowledge collection. PHA-101 documentation reconciliation merged; inventory-drift improvements when relevant.
- Continue PHA-81, PHA-63/PHA-65 and PHA-57 under existing security and source-of-truth rules.

PHA-98: main and PR #80 report all six CI checks successful; the earlier failure is no longer active. Historical failure logs were not available. See Linear for task closure evidence.
