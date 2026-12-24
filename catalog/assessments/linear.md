---
platform_id: PLAT-LINEAR
platform_name: Linear
current_plan: "Free (connected)"
assessed_at: 2026-12-24
next_review_at: 2027-03-24
status: complete
sources:
  - "https://linear.app/pricing (verified 2026-12-24)"
  - "https://linear.app/docs/billing-and-plans (verified 2026-12-24)"
  - "https://linear.app/docs/mcp (verified 2026-12-24)"
  - "https://linear.app/docs/api-and-webhooks (verified 2026-12-24)"
  - "https://linear.app/docs/github (verified 2026-12-24)"
---

# Platform Assessment: Linear

Method: `frameworks/platform-assessment.md`. On-demand reference; not loaded at cold-start boot.

## Baseline

- Plan: Linear Free. Status: connected, including the MCP connector.
- Role: operational task tracking for staff, opportunity pursuit checklists, and won-project milestones. Records of opportunities and projects stay in `registers/` (later Neon).

## Stage 1 — Feature & Tier Matrix

| Feature / sub-product | Neutral capability need | Free plan: verified limit | Paid plan | Lock-in / portability | Source | Verified |
|---|---|---|---|---|---|---|
| Members | Users | Unlimited members | Same | n/a | Pricing | 2026-12-24 |
| Issues | Task tracking | 250 issues. After downgrading, "If you have over 250 issues, you will no longer be able to create new issues." Whether archived issues count toward 250: `unverified` | Basic ($10 per user/month, billed yearly): unlimited issues | Import and export included | Pricing; billing docs | 2026-12-24 |
| Teams | Team separation | 2 teams | Basic 5 teams; Business unlimited | n/a | Pricing | 2026-12-24 |
| Projects, cycles, initiatives | Planning | "Issues, projects, cycles, initiatives": Included | Same | n/a | Pricing | 2026-12-24 |
| File uploads | Attachments | 10 MB per file | Basic: unlimited file uploads | n/a | Pricing | 2026-12-24 |
| GraphQL API and webhooks | Integration | Included; standard API rate limits. Webhooks cover issues, comments, projects, cycles, and more; managing webhooks needs admin permissions | Business: 2× standard rate limits | GraphQL; export included | Pricing; API and webhooks | 2026-12-24 |
| MCP access and agent platform | Model-agnostic agent access | Included. Hosted MCP at `https://mcp.linear.app/mcp`; OAuth 2.1, or bearer token/API key; read-only endpoint `/mcp/readonly`; team scoping | Same | Open protocol | Pricing; MCP docs | 2026-12-24 |
| GitHub integration | Link PRs to issues | Issue sync included on Free | Same | n/a | Pricing | 2026-12-24 |
| Private teams, Insights, SLAs | Advanced controls | Not included | Business ($16 per user/month, billed yearly) | n/a | Pricing | 2026-12-24 |

## Stage 2 — C4 Disposition

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| Issues | `adopt` | Linear (task execution); registers hold the business record | Single task tracker for staff and pursuit checklists | 250 issues |
| Teams | `adopt` | Linear | Separate task spaces within 2 teams | 2 teams |
| Projects | `bridge` | `registers/projects/` | Groups tasks for a won project; the project record stays in Git | n/a |
| Cycles | `defer` | Linear | Useful for sprint cadence later | n/a |
| GraphQL API | `bridge` | Linear | Sync task status; never the record source | Standard rate limits |
| Webhooks | `bridge` | Linear | Notify Workers or GitHub Actions of task changes | Admin needed to manage |
| MCP connector | `bridge` | Linear | Model-agnostic agent access to tasks; prefer read-only where possible | Writes need owner-approved workflow |
| Documents | `reject` | Git (`knowledge/`) | Would split documentation | n/a |
| Customer requests | `reject` | HubSpot (CRM) and `registry/` | Customer records belong elsewhere | n/a |
| Linear Agent / cloud coding agent | `defer` | n/a | Assistants stay interchangeable; usage-based | n/a |

### Disposition summary

- **Adopt:** Issues; Teams.
- **Bridge:** Projects; GraphQL API; webhooks; MCP connector.
- **Defer:** Cycles; Linear Agent.
- **Reject:** Documents; Customer requests.

## Stage 3 — EIP Integration Contracts

| Feature | Mechanism | Direction | Data classes & highest confidentiality tier | Auth / credential pointer | Rate / quota limits | Failure / retry fallback |
|---|---|---|---|---|---|---|
| Issues and Teams | `mcp` or web UI | `bidirectional` | Task titles, owners, status; `Internal`. Reference records by ID; no confidential bodies | Linear OAuth or API key in vault | 250 issues; 2 teams | Owner updates tasks manually |
| Projects | `mcp` | `bidirectional` | Project task grouping; `Internal` | Same | Same | Link by project ID in the register |
| GraphQL API | `rest_graphql_api` | `bidirectional` | Task metadata; `Internal` | API key in vault | Standard rate limits | Retry with backoff |
| Webhooks | `webhook_event` | `outbound` | Task change events; `Internal` | Webhook signing secret in receiver secret store | `unverified` | Poll API on schedule |
| MCP connector | `mcp` | `bidirectional` | Task data; `Internal` | OAuth; vault pointer | Standard limits | Use GraphQL API or manual update |

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability 25%, Security & isolation 20%, AI/MCP & API 15%, Simplicity 15%. Proposed for owner review; no `DEC-*` record created.

### Capability: operational task tracking

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Linear | 4 | 3 | 4 | 5 | 4 | 3.90 |
| GitHub Issues | 5 | 3 | 3 | 4 | 3 | 3.65 |
| Microsoft Planner | 4 | 2 | 4 | 3 | 3 | 3.20 |

Linear 4×0.25 + 3×0.25 + 4×0.20 + 5×0.15 + 4×0.15 = 3.90. GitHub Issues 5×0.25 + 3×0.25 + 3×0.20 + 4×0.15 + 3×0.15 = 3.65. Planner 4×0.25 + 2×0.25 + 4×0.20 + 3×0.15 + 3×0.15 = 3.20.

Outcome: Linear owns operational tasks. GitHub Issues and Planner are not used for tasks.

### Capability: opportunity and project records

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Git registers | 5 | 5 | 4 | 4 | 5 | 4.65 |
| Linear projects | 3 | 3 | 4 | 5 | 4 | 3.65 |

Git 4.65. Linear projects 3×0.25 + 3×0.25 + 4×0.20 + 5×0.15 + 4×0.15 = 3.65.

Outcome: registers (later Neon) hold opportunity and project records; Linear only mirrors active tasks that link to them by ID.

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| Issues approach 250 and closing or archiving finished work is not enough | Linear issue count | Propose Basic ($10 per user/month, billed yearly) |
| More than 2 teams are needed | Team count | Propose Basic (5 teams) |
| Private teams or Insights are needed | Owner request | Consider Business |

## Next review

- 2027-03-24, or when issue count nears 250.
