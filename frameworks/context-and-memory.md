# Framework: Ecosystem-Only Context and Zero-Vendor-Memory Policy

version: 1.0

Core invariant: **no durable fact lives in an AI assistant's private memory.** Every durable fact, rule, preference, active state, decision, entity, forecast, and handoff lives in its canonical ecosystem location. Any fresh model with zero prior chat context must be able to boot from the repository and work identically.

## 1. Rules

1. **The ecosystem is the only source of truth.** Authoritative sources are: this Git repository (`org-intelligence-hub`), the Neon database, SharePoint/Microsoft 365 for raw emails and documents, and the secret vault (or GitHub Secrets / local `.env`) for credentials.
2. **Never rely on vendor memory.** Do not treat an assistant's built-in memory, saved preferences, earlier chat history, or hidden system context as authoritative, even if it seems to remember something. If such memory conflicts with the ecosystem, the ecosystem wins; if it adds something not in the ecosystem, treat it as unverified and propose writing it to the right location.
3. **If it matters, write it down.** A fact, decision, preference, or open question that should survive the session is recorded in its canonical location before the session ends, through the approval rules in `policies/security-approvals.md`.
4. **Unknown means ask or look up.** If the ecosystem does not contain something, say so or ask. Do not fill the gap from memory.
5. **No secrets in the repository.** Credentials are referenced only by pointers such as `env:DB_PRIMARY_URL` (`catalog/storage-routing.yaml`).
6. **Handoffs are files.** Work passes between sessions and assistants only through `state/current.md`, `state/handoff-log.md`, and the registers.

## 2. Where Everything Lives

| What | Canonical location | Notes |
|---|---|---|
| Policies and rules | `policies/` | Authoritative over frameworks |
| Frameworks (runtime kit) | `frameworks/` | This folder |
| Bootstrap prompt | `prompts/bootstrap.md` | Universal start prompt for any assistant |
| Skills | `skills/<slug>/SKILL.md` | Task procedures |
| Personas | `personas/` | Role instructions |
| Capabilities and outcome routes | `catalog/capabilities.yaml` | Machine-readable registry |
| Canonical entities (companies, buyers, suppliers, products, projects index) | **Git**: `registry/*.yaml` | Neon mirrors it (one-way Git to Neon; sync not yet configured) |
| People and roles | `registry/people.yaml` (`PER-*`), `registry/party-roles.yaml` (`ROLE-*`); Neon `people`, `party_roles` | Party-Role model |
| Taxonomy and relations | `registry/taxonomy.yaml`, `registry/relations.yaml` | Controlled vocabularies |
| Active state and handoffs | `state/current.md`, `state/handoff-log.md` | Read at start; write at end |
| Opportunities | **Git**: `registers/opportunities/OPP-*.md` | Includes upstream stages; Neon `opportunities` mirrors it (Git to Neon) |
| Awards | Pre-Neon: **Git**, Post-award section of the linked `OPP-*.md`; Neon `opportunity_awards` (`AWD-*`) after Git to Neon sync | Git to Neon sync |
| Decisions | **Git**: `registers/decisions/DEC-*.md` | Agents only propose (`state: proposed`); Neon `decisions` mirrors it (Git to Neon) |
| Projects | **Git**: `registers/projects/PRJ-*.md` | Delivery plans; Neon `projects` mirrors it (Git to Neon) |
| Lessons learned | **Git**: `LL-*` records from `templates/lessons-learned.md`, beside the linked `OPP-*` or `PRJ-*` record | Knowledge Management, `policies/information-science.md` section 17 |
| Forecasts | Pre-Neon: **Git** `registers/forecasts/FCST-*.md` (from `templates/forecast.md`); Neon `forecasts` after Git to Neon sync | Sync Git to Neon; prediction and `factor_snapshot` never rewritten |
| Temporal events and indicators | **Neon** `temporal_events` (`TEV-*`), `indicators` (`OBS-*`), append-only, bitemporal | `neon_only_deferred` (no Git home; Neon live, verified schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6); views `v_current_temporal_events`, `v_latest_indicators` |
| Intelligence notes | **Neon** `intelligence_notes` (large / overnight ingested corpus and vectors); small notes may be drafted from `templates/intelligence-note.md` | `neon_only_deferred` (no Git home; Neon live, verified schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6) |
| Raw emails and documents | Microsoft 365 SharePoint and Outlook | Raw files stay there; notes link back |
| Staff tasks and milestones | Linear (mirror only) | Registers remain the source of truth |
| Telemetry | **Neon** `telemetry_runs`; format `telemetry/schema.json` | `neon_only_deferred` (no Git home; Neon live, verified schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6) |
| Credentials and secrets | Secret vault, GitHub Secrets, or git-ignored local `.env` | Never in the repository or in assistant memory |

Routing details: `catalog/storage-routing.yaml`.

## 3. Cold-start boot sequence

1. Read `AGENTS.md`.
2. Read `state/current.md`, then only the latest 5 entries of `state/handoff-log.md`.
3. Read this file (`frameworks/context-and-memory.md`).
4. Load `catalog/capabilities.yaml` only on demand, when routing across tools or platforms or checking integrations (not at boot).
5. Read `policies/security-approvals.md` and `policies/agent-operations.md`.
6. Parse the request with `frameworks/prompt-intake.md`.
7. Load the matching `skills/<slug>/SKILL.md` and the frameworks the task needs (`retrieval-protocol.md`, `analytical-methods.md`).
8. Load only the registry entries, records, and `knowledge/domains/` packs for the active dimension slice.
9. Do the work; shape the result with `frameworks/output-contracts.md`.
10. Write back (section 4).

## 4. Session-end write-back checklist

- [ ] Update `state/current.md`: done, decisions, open questions, next steps, blockers.
- [ ] **Append** one entry to `state/handoff-log.md` (date/time with time zone, agent name, summary, files touched). Never edit earlier entries.
- [ ] Save or update the relevant register records (`OPP-*`, `PRJ-*`, `DEC-*`, `LL-*`, `FCST-*`, `AWD-*`) through a branch and pull request, with owner approval where required.
- [ ] Record any durable preference, rule, or fact discovered during the session in its canonical location (section 2), not in assistant memory.
- [ ] Confirm no secrets were written anywhere in the repository.

## 5. Source-of-truth authority (Git vs Neon)

Each data class has exactly one authority. Sync is one way, from the authority to any mirror.

- **Git is the sole source of truth** (one-way sync Git to Neon when Neon is live): `policies/`, `frameworks/`, `skills/`, `schemas/`, `catalog/`, `registry/*.yaml`, `knowledge/`, `registers/decisions/DEC-*.md`, `registers/opportunities/OPP-*.md`, `registers/projects/PRJ-*.md`, plus pre-Neon `registers/forecasts/FCST-*.md`, `AWD-*` summaries in the linked `OPP-*.md`, and `LL-*` records beside the linked `OPP-*` or `PRJ-*`.
- **Neon is the sole source of truth** (live, independently verified schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6): `intelligence_notes` (large/overnight ingested corpus and vectors), `temporal_events` (`TEV-*`), `indicators` (`OBS-*`), and `telemetry_runs`. These are marked `neon_only_deferred` in repository metadata because they have no Git home; agents say so rather than inventing one. Repository schema evidence and live Neon state stay recorded separately (PHA-56 / AUD006).
- Raw emails and documents stay in SharePoint/Microsoft 365; credentials stay in the vault.

## 6. Confidential content in shared state

`state/current.md`, `state/handoff-log.md`, and Git commits must never contain `Confidential-NDA` or `Restricted` bodies, pricing, or sensitive personal PII. Use canonical IDs and sanitized status only. NDA/Restricted bodies stay in scoped SharePoint/Microsoft 365 or in RLS-protected Neon (`policies/security-approvals.md`).
