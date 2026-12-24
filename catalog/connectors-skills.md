# Connector, Tool & Skill Catalog

Every connected platform, connector, skill, and role is listed with its purpose and allowed actions so no agent guesses what it may touch. Approval rules: `policies/security-approvals.md`.

## Skills (in this repository)

Skills follow the open Agent Skills convention: `skills/<slug>/SKILL.md` with `name` and `description` frontmatter (see `skills/README.md`).

| Skill | Purpose | Allowed actions | Approval gates |
|---|---|---|---|
| `skills/intake-opportunity/SKILL.md` | Turn an input into a tracked opportunity and supplier shortlist (lifecycle: define; see `skills/README.md`) | Read repo/registry/DB; draft records and outreach | Confirm `OPP-*` creation; confirm new registry entries; approve assignment; human approval for any send |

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
| Microsoft 365 (Outlook, SharePoint, Teams) | Email sync, document archive, notifications | Read scoped mailboxes/documents once configured | Any send; changing sync scope | Scope not yet decided |
| Power Automate | Email/SharePoint flows, notifications | Run approved flows | New flows or external sends | Planned |
| Linear | Tasks and milestones | Read | Create/assign tasks | Planned |
| Cloudflare Workers | Webhooks, monitors, ingestion | Run deployed workers | Deploy or change workers | Planned |
| Web search | Research gaps | Search public sources | — | Available to assistants |

## MCP primitives (target)

- **Resources:** `state/`, `registry/`, `knowledge/`, `policies/`, `catalog/`, `registers/decisions/`
- **Prompts:** `skills/*/SKILL.md`, `personas/`, `templates/`
- **Tools:** governed writes to registers/Neon, Linear task creation, email draft creation

Update this catalog whenever a connector or skill is added or removed.
