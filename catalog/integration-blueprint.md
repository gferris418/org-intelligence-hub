# Unified Stack Integration Blueprint

On-demand map of how the owner, AI assistants, and platforms connect. It is **not** loaded at cold-start boot. The machine-readable edge list is `catalog/platform-integrations.yaml`; platform limits are in `catalog/platform-capabilities.yaml`; data-class authority is in `catalog/storage-routing.yaml`.

Capability maturity and evidence rules are defined in `catalog/operational-readiness.md`. Legacy setup_status values describe integration configuration, not database provisioning.

## How to read the graph

- **`agent_to_platform`** (dashed edges): an AI assistant or contributor acts on a platform, for example `Grok → GitHub` or `Grok → Linear`.
- **`platform_to_platform`** (solid edges): a native integration, app, webhook, or scheduled job moves data between platforms, for example `Linear ↔ GitHub`.
- Every edge names a **`primary_action_owner`**, the only actor allowed to change the overlapping state, and a **`loop_guard`**, the rule that prevents duplicate writes or circular triggers.

## Topology

```mermaid
flowchart TB
  subgraph L1["Layer 1: AI agents and owner"]
    OWNER["Owner (approves merges and writes)"]
    GROK["Grok"]
    ASST["Portable assistants: Claude, Gemini, Cursor"]
  end

  subgraph L2["Layer 2: primary systems of record and execution"]
    GH["GitHub: policies, registries, registers, CI"]
    OUTLOOK["M365 Outlook: raw email"]
    SP["SharePoint: document archive"]
    TEAMS["Teams: notifications"]
    NEON["Neon: notes corpus, events, indicators, telemetry"]
    CF["Cloudflare Workers / Pages: webhooks, monitors, dashboards"]
    LIN["Linear: operational tasks"]
  end

  subgraph L3["Layer 3: bridges and optional free backups"]
    HS["HubSpot: CRM bridge (read-first)"]
    INF["Infisical: optional CI secret sync"]
    TG["Telegram: optional alerts"]
    PA["Power Automate: standard connectors"]
  end

  GROK -.->|agent_to_platform: MCP, branches and PRs| GH
  GROK -.->|agent_to_platform: MCP, read and propose tasks| LIN
  GROK -.->|agent_to_platform: MCP, read-first| HS
  ASST -.->|agent_to_platform: Git / MCP / bootstrap| GH
  OWNER -.->|review and merge| GH

  LIN <-->|platform_to_platform: Linear GitHub App| GH
  OUTLOOK -->|platform_to_platform| PA
  PA -->|platform_to_platform: archive raw email| SP
  GH -->|platform_to_platform: webhook / repository_dispatch| CF
  GH -->|platform_to_platform: deploy dashboard on push| CF
  CF -->|platform_to_platform: pooled Postgres + RLS| NEON
  GH -->|platform_to_platform: scheduled batch| NEON
  GH -->|platform_to_platform: PR schema branch| NEON
  INF -.->|platform_to_platform: optional one-way sync| GH
  CF -->|platform_to_platform: alert webhook| TEAMS
  CF -.->|platform_to_platform: optional alert| TG
```

Dashed edges are agent actions or optional, not-yet-configured links. Solid edges are platform-to-platform flows.

## Edge register

| Edge ID | Type | Path | Status | Primary action owner |
|---|---|---|---|---|
| `grok-to-github` | `agent_to_platform` | Grok → GitHub (MCP) | Active | Owner for merges; Grok writes branches only |
| `grok-to-linear` | `agent_to_platform` | Grok → Linear (MCP) | Active | Linear GitHub integration for PR-linked status; owner approves task creation |
| `grok-to-hubspot` | `agent_to_platform` | Grok → HubSpot (MCP) | Active, read-first | Registry and registers |
| `assistants-to-github` | `agent_to_platform` | Claude / Gemini / Cursor → GitHub | Active | Owner for merges |
| `github-codespaces-dev` | `agent_to_platform` | Contributor / assistant → Codespaces → GitHub | Ready on Free | Contributor, through branch and PR |
| `github-to-linear-sync` | `platform_to_platform` | Linear ↔ GitHub (native GitHub App) | Optional / native | Linear GitHub App for PR-linked status |
| `m365-to-hub` | `platform_to_platform` | Outlook → Power Automate → SharePoint → hub | Optional; mailbox scope pending | Power Automate flow for the archive |
| `github-to-cloudflare-workers-events` | `platform_to_platform` | GitHub → Cloudflare Workers | Optional | Worker for event handling |
| `github-to-cloudflare-dashboard` | `platform_to_platform` | GitHub → Cloudflare Pages | Optional | Cloudflare Pages deployment |
| `compute-to-neon` | `platform_to_platform` | Workers and Actions → Neon | Deferred; integration configuration pending | Scheduled Actions batch for bulk ingestion |
| `github-pr-to-neon-branch` | `platform_to_platform` | GitHub PRs ↔ Neon branches | Deferred; integration configuration pending | Actions workflow for the PR branch |
| `infisical-to-github-actions` | `platform_to_platform` | Infisical → GitHub Actions | Optional backup | Infisical sync |
| `cloudflare-to-alerts` | `platform_to_platform` | Workers → Teams / Telegram | Optional | Detecting Worker |

## Multi-hop de-duplication rules

### The Grok ↔ GitHub ↔ Linear triangle

Grok can reach GitHub and Linear directly, and Linear is connected to GitHub through its native GitHub App. Without a rule, the same issue could be closed twice or reopened by an agent after the integration changed it.

| Situation | Who acts | Rule |
|---|---|---|
| Change policies, schema, or code | Grok → GitHub | Grok writes a branch and pull request. Never push to `main`. |
| Pull request merged that links a Linear issue | Linear ↔ GitHub native integration | Linear moves the linked issue automatically. Grok does **not** manually close, reopen, or re-transition that issue. |
| Create a task for an `OPP-*` or `PRJ-*` record | Grok → Linear, after owner approval | Search Linear for the record ID or linked PR first; reuse the existing issue instead of creating another. |
| Read task status for a report | Grok → Linear (read) | Read only; report what Linear shows. |
| Link tasks back to records | Registers | Store `linear_ref` / `linear_project` in the register; Linear does not become the record. |

### Beyond the triangle

| Overlap | Primary action owner | Loop guard |
|---|---|---|
| Email archived to SharePoint and normalized to a note | Power Automate for the archive; Actions/Workers for the note | One archive per message ID; one note per source message ID; no write back to Outlook |
| Repository events handled at the edge | Cloudflare Worker | Deduplicate by delivery ID; ignore self-generated events; no `repository_dispatch` in response to a `repository_dispatch` event |
| Writes to Neon from Workers and Actions | One writer job per data class | Idempotent upserts by canonical ID or content hash |
| CI secrets | Infisical sync, if adopted | One-way sync; no manual edits of synced secrets in GitHub |
| Alerts | Detecting Worker | One alert per event ID with a cooldown; alerts trigger no writes |
| CRM mirrors | Registry and registers | HubSpot never creates canonical IDs; conflicts resolve to Git |
| Dashboard deploys | Cloudflare Pages | Deploy on push to `main` only; never commit back |

## Five end-to-end business flows

### 1. Opportunity intake and canonical registration

1. A tender notice, email, or request arrives (Outlook, web, or owner input).
2. The assistant runs intake (`skills/intake-opportunity/SKILL.md`) and matches buyers and products to canonical IDs in `registry/`.
3. The opportunity record is written to `registers/opportunities/` through a branch and pull request (`grok-to-github`).
4. Pursuit tasks may be proposed in Linear (`grok-to-linear`); HubSpot is read only for CRM context (`grok-to-hubspot`).
5. Owner reviews and merges.

### 2. Overnight email and web intelligence sync

1. Power Automate (standard connectors) archives approved-mailbox email and attachments to SharePoint (`m365-to-hub`).
2. Cloudflare Cron Triggers or GitHub Actions collect public web/RSS sources.
3. Items are normalized into intelligence notes with canonical IDs and confidentiality tiers.
4. Notes go to Neon when live (`compute-to-neon`); before that, to the pre-Neon homes in `catalog/storage-routing.yaml`.
5. Raw and confidential bodies stay in Microsoft 365.

### 3. Policy, schema, and code PR governance

1. Grok or another assistant creates a branch from `main` (`grok-to-github`, `assistants-to-github`).
2. CI runs `validate` and `validate-sql`; schema PRs may use a Neon branch (`github-pr-to-neon-branch`).
3. If the PR links a Linear issue, the Linear GitHub integration updates that issue on merge (`github-to-linear-sync`).
4. Owner reviews and merges. Agents do not re-close PR-linked issues.

### 4. Win-to-delivery project handoff

1. A won opportunity gets a `PRJ-*` record in `registers/projects/`.
2. Delivery milestones are proposed as Linear tasks or a Linear project linked by `linear_ref`.
3. Staff work the tasks in Linear; PR-linked status follows the native integration.
4. Outlook is monitored for delivery correspondence; raw mail stays in Microsoft 365 and relevant items become notes.

### 5. Telemetry, forecast calibration, and monthly tier freshness

1. Runs and quota hits are recorded as telemetry (Neon when live).
2. Forecasts in `registers/forecasts/` are scored and calibrated with `scripts/score_forecast.py`.
3. Telemetry summaries may feed a Cloudflare Pages dashboard behind access control (`github-to-cloudflare-dashboard`).
4. Monthly, platform limits are re-checked against sources in `catalog/platform-capabilities.yaml`, including `backup_alternatives` and `do_not_adopt`.
5. Failures can alert through Teams or Telegram (`cloudflare-to-alerts`) once approved.

## System-of-record matrix

| Data class | Primary owner | Allowed bridges | Confidentiality ceiling |
|---|---|---|---|
| Policies, frameworks, skills, schemas, catalogs | GitHub (Git) | Assistants via branches and PRs | Internal |
| Canonical entities (`registry/`) | GitHub (Git) | HubSpot mirror keyed by canonical ID | Internal |
| Opportunities, projects, decisions, forecasts (registers) | GitHub (Git); Neon mirror later, one-way from Git | Linear tasks linked by ID | Internal |
| Intelligence notes corpus and vectors | Neon (pre-Neon homes per routing file) | Actions / Workers writers | Internal unless policy allows more |
| Temporal events, indicators, telemetry | Neon | Actions / Workers writers; dashboard summaries | Internal |
| Raw email, tender PDFs, contracts, confidential bodies | Microsoft 365 (Outlook / SharePoint) | Power Automate archive | Confidential-NDA / Restricted stay here |
| Operational tasks | Linear | Native GitHub integration; agents read or propose | Internal |
| CRM activity | HubSpot (bridge only) | Read-first MCP | Internal |
| Credentials and secrets | Vault | GitHub Actions secrets; optional Infisical sync | Never in Git |

## Free-tier backups

Verified backup alternatives and platforms not to adopt are recorded in `catalog/platform-capabilities.yaml` under `backup_alternatives` and `do_not_adopt`. Adopting any backup needs owner approval.

## No Direct Line to Production Systems

- AI agents **read context, diagnose, and propose**. They have no direct line to production systems: they do not change production data, deploy, merge to `main`, send external messages, or activate decisions on their own.
- Agent output reaches production only through the Operations Layer: a reviewed branch and pull request, an approved task, or a decision approved by someone with authority (`policies/security-approvals.md`). The system that owns the data applies the change.
- **Genealogy logging:** every production change records who did what, when, and with what sign-off. For decisions, that is `owner`, `authority_limit`, `evidence`, `decided_on`, and, for a departure from a rule, `decision_type: exception` with `exception_reason`. Git history and pull-request reviews record repository changes.
- An exception without a recorded `exception_reason` and approver is incomplete; flag it rather than treating it as approved.
- Visual: `diagrams/posters/operations-layer.html`.

Edges in `catalog/platform-integrations.yaml` name the `primary_action_owner` that applies changes on each link; agents propose, and the owning actor writes.
