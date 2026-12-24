# org-intelligence-hub

Model-agnostic AI intelligence, canonical entity registry, and opportunity management policy hub.

This repository is the **policy and context hub** for the AI Intelligence & Opportunity System (Paper Definition v0.3). It holds guidelines, schemas, canonical IDs, scoring rubrics, personas, skills, and human-readable shared state. AI assistants (Grok, Gemini, Claude, and others) and workflow automations **execute against these rules**; the repo itself is not an execution monolith. Updating one policy here updates every agent without redeploying code.

Primary structured database: **Neon (Serverless Postgres + pgvector)**. See `db/neon-schema.sql`.

---

## Agent startup read order

Any connected AI assistant starts a session by reading, in this order:

1. `state/current.md` — active work, recent decisions, open questions.
2. `policies/security-approvals.md` — what you may do automatically vs. what needs human approval.
3. `catalog/storage-routing.yaml` — where each data class lives (GitHub, Neon, M365, local desktop) and the **credential pointer** (never a raw secret).
4. `catalog/connectors-skills.md` — which tools and skills you may use, and for what.
5. The persona file for the role you were asked to play (`personas/`).
6. The skill for the task (`skills/`), plus `registry/` files needed to resolve entities to canonical IDs.
7. Relevant `knowledge/domains/` packs before doing research; check internal knowledge before going to the web.

If a file you need does not exist or is empty, say so and ask. Do not fill gaps from generic model memory and present them as system facts.

## Shutdown / handoff protocol

Before ending a session (or switching to another assistant):

1. Update `state/current.md`: what was done, decisions made, open questions, next steps, and who/what is blocked.
2. Append one entry to `state/handoff-log.md` (date/time in Asia/Dhaka, assistant name, summary, files touched).
3. Record bid/no-bid or other business decisions in `registers/decisions/` using the decision log format.
4. Leave no raw secrets, tokens, or credentials in any file. Use pointers only (see `catalog/storage-routing.yaml`).
5. Commit with a clear message. Changes to policies, registry IDs, or approval rules should be reviewable by the owner.

## Core principles

- **Policy hub, not execution monolith.** Rules live here; agents and automations execute them.
- **Self-contained agent enablement.** `knowledge/`, `skills/`, `policies/`, and `registry/` give agents the domain knowledge and procedures they need so they do not drift or rely on model memory.
- **Model-agnostic continuity.** `state/current.md` lets work resume cleanly across Grok, Gemini, and Claude.
- **Information science discipline.** Every email, tender, product note, and web update is classified by domain, industry, sector, and format, stored as readable Markdown alongside structured records.
- **From data lake to decision engine.** Collection feeds tender scoring, demand forecasting, and win/loss feedback loops.
- **Lean Data Fabric (no rip-and-replace).** `catalog/storage-routing.yaml` and `registry/` connect data where it already lives (M365 SharePoint/Outlook, Linear, Neon, local desktop) instead of migrating it into one store.
- **One clean tool per tier.** Microsoft 365 Business Basic plus free tiers on GitHub, Cloudflare, Linear, and Neon; memory and state stay decoupled from any single model.
- **Start as a skill, promote to an agent.** Skills (`skills/*.md`) stay under 500 lines and use scripts for fixed steps. Promote to an autonomous agent only when a job needs its own tools, loop, or permissions, and always with a hard turn cap and an independent checker.
- **Hybrid Orchestration + Choreography.** Strict step-by-step orchestration with human-in-the-loop on the critical path (intake, validation, approval, outreach, bid decisions). Async workers (GitHub Actions, Cloudflare Workers, Power Automate) handle indexing, tagging, and notifications.
- **3-tier Trust Stack.** Trust in Information → Trust in Intelligence → Trust in Actions; each tier inherits the one below.
- **External verification.** Validate outside the LLM: deterministic schema checks, reproducible failure replays, data lineage, and real business outcomes (see `evals/README.md`).

## MCP 3-primitive map

The repository is designed to be exposed to any AI host through MCP using three primitives.

| Primitive | What it exposes | Examples in this repo |
|---|---|---|
| **Resources** (read-only context) | Current state, registry, knowledge, policies | `state/current.md`, `registry/*.yaml`, `knowledge/**`, `policies/**`, `catalog/**` |
| **Prompts** (reusable instructions) | Skills, personas, templates | `skills/intake-opportunity.md`, `personas/*.md`, `templates/*.md` |
| **Tools** (governed actions) | Writes and external actions, each behind the approval rules in `policies/security-approvals.md` | Create/update `OPP-*` records, query/write Neon, create Linear tasks, draft (not send) email |

A future free Cloudflare Worker MCP server can serve all three to any assistant. Until then, assistants read the files directly.

## Repository layout

```
org-intelligence-hub/
├── README.md                     # This file: startup order, handoff protocol, MCP map, principles
├── state/
│   ├── current.md                # Human-readable handoff state
│   └── handoff-log.md            # Chronological audit trail across assistants
├── registry/
│   ├── buyers.yaml               # Canonical buyer/ministry/department IDs + aliases
│   ├── suppliers.yaml            # Canonical vendor/manufacturer IDs + aliases
│   ├── products.yaml             # Canonical product & capability taxonomy
│   └── projects.yaml             # PRJ-* master index
├── registers/
│   ├── opportunities/            # OPP-* pursuit records (Markdown + frontmatter)
│   ├── projects/                 # PRJ-* delivery workspaces
│   └── decisions/                # Bid/no-bid decision & assumption logs
├── knowledge/
│   ├── domains/                  # Grounded domain/sector/ministry reference packs
│   └── patterns/                 # Evaluated analytical & database patterns
├── skills/                       # Reusable step-by-step agent skills
├── policies/                     # Information science, intake, scoring, security & approvals
├── personas/                     # CEO advisor, researcher, project coordinator
├── catalog/                      # Platforms, connectors/skills, storage routing, subscriptions
├── templates/                    # Opportunity, project delivery, intelligence note
├── db/
│   └── neon-schema.sql           # Neon Postgres + pgvector schema
├── telemetry/
│   └── schema.json               # Run log format for the 8 lean telemetry metrics
├── evals/
│   └── README.md                 # External verification & failure replay guide
└── .github/workflows/
    └── validate.yml              # Deterministic CI: YAML/JSON syntax + secret scan
```

## Canonical ID conventions

| Entity | Format | Example |
|---|---|---|
| Buyer / Ministry / Department | `ENT-BUY-<COUNTRY>-<SLUG>` | `ENT-BUY-BD-NAVY` |
| Vendor / Supplier | `ENT-SUP-<COUNTRY>-<SLUG>` | `ENT-SUP-<COUNTRY>-<SLUG>` |
| Product / Capability | `PRD-<DOMAIN>-<SLUG>` | `PRD-MAR-COASTAL-RADAR` |
| Opportunity | `OPP-<YEAR>-<SEQ>` | `OPP-2026-001` |
| Project (Won) | `PRJ-<YEAR>-<SEQ>` | `PRJ-2026-001` |

IDs are immutable once assigned. Names, spellings, abbreviations, and Bangla names are stored as aliases.

## Initial focus domains

1. Bangladesh Navy / Maritime — `ENT-BUY-BD-NAVY`, `ENT-BUY-BD-BCG`, `ENT-BUY-BD-MOS`
2. Bangladesh Government Ministries & Agencies — `ENT-BUY-BD-MOD`, `ENT-BUY-BD-MHA`, `ENT-BUY-BD-DGDP`
3. Defense, Radar & Security Equipment — `PRD-MAR-COASTAL-RADAR`, `PRD-MAR-VTS`, `PRD-SEC-BORDER-SURV`, `PRD-DEF-COMMS`

## Status

Scaffold only (v0.3 on paper → repository initialized Dec 24, 2026). No opportunities, suppliers, projects, or intelligence notes have been recorded yet. See `state/current.md` for open decisions.
