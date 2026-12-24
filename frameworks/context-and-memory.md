# Framework: Ecosystem-Only Context and Zero-Vendor-Memory Policy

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
| Canonical entities (companies, buyers, suppliers, products, projects index) | `registry/*.yaml`; Neon `own_companies`, `entities`, `entity_aliases`, `entity_edges` | YAML is the human-readable registry; Neon is provisioned later |
| People and roles | `registry/people.yaml` (`PER-*`), `registry/party-roles.yaml` (`ROLE-*`); Neon `people`, `party_roles` | Party-Role model |
| Taxonomy and relations | `registry/taxonomy.yaml`, `registry/relations.yaml` | Controlled vocabularies |
| Active state and handoffs | `state/current.md`, `state/handoff-log.md` | Read at start; write at end |
| Opportunities and awards | `registers/opportunities/` (`OPP-*`); Neon `opportunities`, `opportunity_awards` (`AWD-*`) | Includes upstream stages and post-award outcomes |
| Decisions | `registers/decisions/` (`DEC-*`); Neon `decisions` | Agents only propose (`state: proposed`) |
| Projects | `registers/projects/` (`PRJ-*`); Neon `projects` | Delivery plans |
| Lessons learned | `LL-*` records from `templates/lessons-learned.md`, stored in the repository with the linked `OPP-*` / `PRJ-*` record | Knowledge Management, `policies/information-science.md` section 17 |
| Forecasts | `FCST-*` records from `templates/forecast.md`; Neon `forecasts` | Prediction and `factor_snapshot` never rewritten |
| Temporal events and indicators | Neon `temporal_events`, `indicators` (append-only, bitemporal) | Views `v_current_temporal_events`, `v_latest_indicators` |
| Intelligence notes | Markdown notes from `templates/intelligence-note.md`; Neon `intelligence_notes` | Normalized emails, articles, tenders |
| Raw emails and documents | Microsoft 365 SharePoint and Outlook | Raw files stay there; notes link back |
| Staff tasks and milestones | Linear (mirror only) | Registers remain the source of truth |
| Telemetry | Neon `telemetry_runs`; `telemetry/schema.json` | Run metrics |
| Credentials and secrets | Secret vault, GitHub Secrets, or git-ignored local `.env` | Never in the repository or in assistant memory |

Routing details: `catalog/storage-routing.yaml`.

## 3. Cold-start boot sequence

1. Read `AGENTS.md`.
2. Read `state/current.md`, then the latest entries of `state/handoff-log.md`.
3. Read this file (`frameworks/context-and-memory.md`).
4. Read `catalog/capabilities.yaml` to see what each component can do and which outcome route applies.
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
