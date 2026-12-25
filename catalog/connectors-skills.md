# Connector, Tool & Skill Catalog

Every connected platform, connector, skill, and role is listed with its purpose and allowed actions so no agent guesses what it may touch. Approval rules: `policies/security-approvals.md`.

**Machine-readable source of truth:** `catalog/capabilities.yaml` (schema `schemas/capabilities.schema.json`) records each AI agent, skill, persona, platform, application, connector/plugin, and tool with its capabilities, limitations, processing model, integrations, approval gates, and fallbacks, plus end-to-end `outcome_routes`. This page is the human-readable companion; if the two differ, check `catalog/capabilities.yaml` and update this page. CI validates the registry (`scripts/validate.py`, check "Check capability and outcome registry").

## Skills (in this repository)

Skills follow the open Agent Skills convention: `skills/<slug>/SKILL.md` with `name` and `description` frontmatter (see `skills/README.md`).

| Skill | Purpose | Allowed actions | Approval gates |
|---|---|---|---|
| `skills/intake-opportunity/SKILL.md` | Turn an input into a tracked opportunity and supplier shortlist (lifecycle: define; see `skills/README.md`) | Read repo/registry/DB; draft records and outreach | Confirm `OPP-*` creation; confirm new registry entries; approve assignment; human approval for any send |
| `skills/research-gap/SKILL.md` | Close knowledge gaps with sourced research and draft intelligence notes (lifecycle: research) | Read internal sources; search public web/X for gaps; draft notes | Owner approval before adding subscriptions; owner confirmation before new `ENT-*`, `PER-*`, `PRD-*` entries |
| `skills/score-opportunity/SKILL.md` | Score an `OPP-*` against the rubric and domain pack; optional `FCST-*` forecast (lifecycle: score) | Read records and rubric; draft scores, forecasts, and `DEC-*` proposals | Owner makes go/no-go decisions; weight changes need an owner-approved pull request |
| `skills/deliver-project/SKILL.md` | Win-to-delivery handoff, delivery tracking, email triage, close-out (lifecycle: deliver) | Draft `PRJ-*` plans, Linear proposals, response drafts, `LL-*` reviews | Confirm `PRJ-*` creation; approve Linear task creation/assignment; explicit approval for any send |
| `skills/verify-and-calibrate/SKILL.md` | Validation, output guardrails, forecast scoring, calibration proposals (lifecycle: verify) | Run `scripts/validate.py`; compute metrics; draft proposals | Policy or weight changes ship as owner-approved pull requests logged as `DEC-*` (`policy_change`) |
| `skills/onboard-employee/SKILL.md` | Onboard a human or agent with scoped roles and access | Draft onboarding and access requests | Owner approves access and roles |
| `skills/swap-tool/SKILL.md` | Evaluate and replace a tool within the portability policy | Inspect and propose adapter changes | Owner approves tool changes and subscriptions |
| `skills/allocate-identifier/SKILL.md` | Propose serial UID allocation | Resolve first; run identifier proposal | Owner-reviewed PR; preserve prior allocations |
| `skills/audit-identifiers/SKILL.md` | Check identity coverage and allocation lineage | Read-only validation and tests | Report discrepancies; no silent rekeying |
| `skills/resolve-identifier/SKILL.md` | Resolve an exact UID, alias or locator | Read-only lookup | Stop on ambiguity; native access controls apply |

| `skills/secret-scan-and-rotation/SKILL.md` | Redacted secret-hygiene review and owner-approved rotation-first remediation planning. | Read and draft within authorized scope | Owner approval for publication, writes, or external action as applicable |
| `skills/improve-codebase/SKILL.md` | Read-only code audit and self-contained implementation handoff planning. | Read and draft within authorized scope | Owner approval for publication, writes, or external action as applicable |
| `skills/pr-reviewer/SKILL.md` | Evidence-grounded PR review separate from implementation and merge authorization. | Read and draft within authorized scope | Owner approval for publication, writes, or external action as applicable |

## Personas

| Persona | Purpose | Mode |
|---|---|---|
| `personas/ceo-advisor.md` | Strategic recommendations | Recommend-only |
| `personas/researcher.md` | Research and subscriptions | Draft notes; subscriptions need approval |
| `personas/project-coordinator.md` | Delivery and email triage | Draft updates; no sends |

## Connectors / platforms

| Connector | Purpose | Allowed by default | Requires approval | Status |
|---|---|---|---|---|
| GitHub | Read/write this policy hub | Read; propose commits | Policy/registry/approval-rule changes | Connected by owner |
| Neon | Structured data and vector search | Read queries | Writes to business tables | Not yet provisioned |
| Microsoft 365 (Outlook, SharePoint, Teams) | Email sync, document archive, notifications | Read scoped mailboxes/documents once configured | Any send; changing sync scope | Active subscription; automated sync scope_pending |
| Power Automate | Email/SharePoint flows, notifications | Run approved flows | New flows or external sends | Planned |
| Linear | Tasks and milestones | Read | Create/assign tasks | Connected |
| HubSpot | CRM | Read | Writes and any external action (hub usage not yet documented) | Connected |
| X (public data plugin) | Public X data for research | Read public data | Any posting or messaging | Connected |
| Cloudflare Workers | Webhooks, monitors, ingestion | Run deployed workers | Deploy or change workers | Planned |
| Web search | Research gaps | Search public sources | — | Available to assistants |

## MCP primitives (target)

- **Resources:** `state/`, `registry/`, `knowledge/`, `policies/`, `catalog/`, `registers/decisions/`
- **Prompts:** `skills/*/SKILL.md`, `personas/`, `templates/`
- **Tools:** governed writes to registers/Neon, Linear task creation, email draft creation

Update this catalog whenever a connector or skill is added or removed.

**Replit:** deprecated and replaced by Cloudflare Pages for dashboards (see `catalog/platform-integrations.yaml`, `github-to-cloudflare-dashboard`). Do not propose Replit.
