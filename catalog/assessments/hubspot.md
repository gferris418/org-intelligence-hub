---
platform_id: app-hubspot
platform_name: HubSpot CRM
current_plan: "Connected CRM connector; subscription tier not recorded in this repository (assessed against HubSpot free tools)"
assessed_at: 2026-12-24
next_review_at: 2027-03-24
status: complete
sources:
  - "https://www.hubspot.com/pricing/crm (verified 2026-12-24)"
  - "https://www.hubspot.com/pricing/sales (verified 2026-12-24)"
  - "https://knowledge.hubspot.com/getting-started/frequently-asked-questions (verified 2026-12-24)"
  - "https://developers.hubspot.com/docs/developer-tooling/platform/usage-guidelines (verified 2026-12-24)"
  - "https://developers.hubspot.com/docs/build-with-ai/remote-mcp-server (verified 2026-12-24)"
  - "https://knowledge.hubspot.com/connected-email/connect-your-inbox-to-hubspot (verified 2026-12-24)"
---

# Platform Assessment: HubSpot

Method: `frameworks/platform-assessment.md`. On-demand reference; not loaded at cold-start boot.

## Baseline

- HubSpot is connected as a CRM connector. The repository does not record the subscription tier, and no repository policy defines HubSpot data flows yet (`catalog/capabilities.yaml`, `app-hubspot`). Limits below are for HubSpot free tools; the owner should confirm the actual tier.
- Writes to HubSpot are treated as needing owner approval until usage rules are documented.

## Stage 1 — Feature & Tier Matrix

| Feature / sub-product | Neutral capability need | Free tools: verified limit | Paid tier | Lock-in / portability | Source | Verified |
|---|---|---|---|---|---|---|
| Users | CRM users | "Free for up to 2 users." | Starter from $7/mo/seat (promotional) or $20/mo/seat | Export available | Pricing CRM | 2026-12-24 |
| Contacts and records | Contact database | Depends on pricing model: "Seat-based pricing model: You can store up to 1,000 contacts and have up to 2 users." "HubSpot Flexible Seats-and-Credits Pricing: You can store up to 3,000 records across all CRM objects, such as contacts, companies, deals, and tickets." Which model this account uses: `unverified` | Higher limits on paid tiers | Export | Knowledge base FAQ | 2026-12-24 |
| Companies | Organization records | Included as a CRM object; separate free record limit: `unverified` | n/a | Export | FAQ | 2026-12-24 |
| Deals and pipelines | Sales pipeline | Pipelines on free tools: the pricing table leaves the free cell blank; `unverified`. Starter: "Up to 15 total pipelines per account across object types." | Professional up to 100; Enterprise up to 350 | Export | Pricing sales | 2026-12-24 |
| Tickets | Service requests | Included as a CRM object; free limit `unverified` | n/a | Export | FAQ | 2026-12-24 |
| Reporting | Dashboards | 10 dashboards, 50 reports per dashboard | Starter 30 dashboards | n/a | Pricing CRM | 2026-12-24 |
| Email logging | Log inbox email to CRM | Connect Gmail, Outlook, Exchange, or IMAP to log emails; plan gating not shown in fetched text: `unverified` | n/a | Logged copies stay in HubSpot | Connect inbox | 2026-12-24 |
| API | Programmatic access | Privately distributed apps on Free and Starter: 100 requests per 10 seconds per app; 250,000 per day per account | Professional: 190 per 10 seconds; 625,000 per day | REST | API usage guidelines | 2026-12-24 |
| Webhooks | Change notifications | Webhook subscriptions through apps (up to 1,000 per app). Workflow webhook actions need Marketing Hub Enterprise. Availability for this account: `unverified` | n/a | HTTP callbacks | API usage guidelines | 2026-12-24 |
| Remote MCP server | Model-agnostic agent access | Publicly hosted endpoint (`https://mcp.hubspot.com`) using OAuth; reads, writes, and updates contacts, companies, deals, tickets | n/a | Open protocol | MCP server | 2026-12-24 |
| Marketing email | Bulk email | 2,000 email sends per calendar month, with HubSpot branding | Starter higher | n/a | Pricing CRM | 2026-12-24 |

## Stage 2 — C4 Disposition

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| Contacts (commercial relationship contacts) | `bridge` | `registry/` for canonical entities; HubSpot for day-to-day CRM activity | HubSpot may track interactions, but canonical IDs and entity facts live in the registry | Record limits by pricing model |
| Companies | `bridge` | `registry/buyers.yaml`, `registry/suppliers.yaml`, `registry/companies.yaml` | Prevents a second entity master; HubSpot companies map to canonical IDs | n/a |
| Deals | `bridge` | `registers/opportunities/` (later Neon) | Opportunity records and decisions live in the registers; a HubSpot deal may mirror status only | Pipeline limits `unverified` on free |
| Pipelines | `defer` | Registers | Use only if the owner wants a CRM pipeline view | n/a |
| Tickets | `reject` | Linear | Service/task tracking belongs to Linear | n/a |
| Email logging | `defer` | Microsoft 365 (raw email) | Raw email stays in Microsoft 365; logging copies into HubSpot needs owner decision | Plan gating `unverified` |
| API | `bridge` | Source systems | Read CRM activity; writes need approval | 100 requests per 10 seconds; 250,000 per day |
| Webhooks | `defer` | n/a | No sync designed yet | Availability `unverified` |
| MCP connector | `bridge` | Source systems | Read-only use by default; writes need owner approval | OAuth |
| Marketing email | `reject` | Microsoft 365 Outlook for correspondence | No marketing automation need; external sends need approval | n/a |
| Reporting dashboards | `defer` | n/a | Cloudflare Pages is the planned dashboard tier | n/a |

### Disposition summary

- **Adopt:** none. HubSpot is not the system of record for any data class in this hub.
- **Bridge:** Contacts; Companies; Deals; API; MCP connector (read-first).
- **Defer:** Pipelines; email logging; webhooks; reporting dashboards.
- **Reject:** Tickets (Linear); marketing email.

### System-of-record boundary vs Neon and registry/

| Data class | Authority | HubSpot role |
|---|---|---|
| Canonical entities (buyers, suppliers, own companies, products) | Git `registry/` | Optional mirror keyed by canonical ID; never edited as the master |
| Opportunities, decisions, projects | Git `registers/` | Optional deal mirror keyed by `OPP-*` ID |
| Intelligence notes, temporal events, indicators, telemetry | Neon | None |
| Raw email and confidential documents | Microsoft 365 / SharePoint | None unless the owner approves email logging |

Rule: HubSpot never creates canonical IDs, and any HubSpot record that mirrors a registry or register entry stores that entry's ID. Conflicts are resolved in favour of the authority above.

## Stage 3 — EIP Integration Contracts

| Feature | Mechanism | Direction | Data classes & highest confidentiality tier | Auth / credential pointer | Rate / quota limits | Failure / retry fallback |
|---|---|---|---|---|---|---|
| Contacts, Companies, Deals (read) | `rest_graphql_api` | `inbound` | CRM activity and `Public`/`Internal` properties; no confidential bodies | OAuth or private app token in vault | 100 requests per 10 seconds; 250,000 per day | Use registry and registers directly |
| API writes | `rest_graphql_api` | `outbound` | Mirror fields plus canonical ID; `Internal` | Same | Same | Owner approval required; no automatic writes |
| MCP connector | `mcp` | `bidirectional` | Same | OAuth; vault pointer | Same API limits | Read-only fallback; ask owner before writes |

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability 25%, Security & isolation 20%, AI/MCP & API 15%, Simplicity 15%. Proposed for owner review; no `DEC-*` record created.

### Capability: canonical organization and entity master

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Git `registry/` | 5 | 5 | 4 | 4 | 4 | 4.50 |
| HubSpot Companies | 3 | 3 | 4 | 5 | 4 | 3.65 |
| Neon (later mirror) | 4 | 5 | 5 | 5 | 3 | 4.45 |

Registry 5×0.25 + 5×0.25 + 4×0.20 + 4×0.15 + 4×0.15 = 4.50. HubSpot 3×0.25 + 3×0.25 + 4×0.20 + 5×0.15 + 4×0.15 = 3.65. Neon 4×0.25 + 5×0.25 + 5×0.20 + 5×0.15 + 3×0.15 = 4.45.

Outcome: the Git registry stays the entity master. HubSpot companies are a bridge keyed by canonical ID.

### Capability: opportunity pipeline record

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Git registers (later Neon) | 5 | 5 | 4 | 4 | 5 | 4.65 |
| HubSpot Deals | 3 | 3 | 4 | 5 | 4 | 3.65 |
| Linear projects | 3 | 3 | 4 | 5 | 4 | 3.65 |

Outcome: registers own opportunity records; HubSpot deals and Linear projects may mirror status only.

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| CRM records approach the free limit (1,000 contacts or 3,000 records, depending on pricing model) | HubSpot limits view | Confirm pricing model; archive unused records or propose Starter |
| More than 2 CRM users are needed | User count | Propose Starter |
| Owner defines HubSpot workflows that need pipelines or webhooks | Owner decision | Document data mapping and sync rules first |

## Next review

- 2027-03-24, or when the owner confirms the HubSpot tier and intended CRM use.
