---
platform_id: PLAT-M365
platform_name: Microsoft 365 Business Basic
current_plan: "Microsoft 365 Business Basic (existing paid subscription)"
assessed_at: 2026-12-24
next_review_at: 2027-03-24
status: complete
sources:
  - "https://www.microsoft.com/en-us/microsoft-365/business/microsoft-365-business-basic (verified 2026-12-24)"
  - "https://learn.microsoft.com/en-us/power-platform/admin/power-automate-licensing/deep-dive-on-specific-license (verified 2026-12-24)"
  - "https://learn.microsoft.com/en-us/power-platform/admin/power-automate-licensing/types (verified 2026-12-24)"
  - "https://learn.microsoft.com/en-us/connectors/postgresql/ (verified 2026-12-24)"
  - "https://learn.microsoft.com/en-us/connectors/sql/ (verified 2026-12-24)"
  - "https://learn.microsoft.com/en-us/connectors/webcontents/ (verified 2026-12-24)"
  - "https://learn.microsoft.com/en-us/power-platform/admin/api-request-limits-allocations (verified 2026-12-24)"
  - "https://www.microsoft.com/en-us/power-platform/products/power-automate/pricing (verified 2026-12-24)"
  - "https://learn.microsoft.com/en-us/graph/throttling-limits (verified 2026-12-24)"
---

# Platform Assessment: Microsoft 365 Business Basic

Method: `frameworks/platform-assessment.md`. On-demand reference; not loaded at cold-start boot.

## Baseline

- Tenant: Microsoft 365 business tenant. Plan: Business Basic, already paid.
- Role in the ecosystem: email, document archive, notifications, and standard-connector automation. `catalog/storage-routing.yaml` makes Microsoft 365 the sole authority for raw emails, tender PDFs, brochures, contracts, and `Confidential-NDA` / `Restricted` bodies.
- Automated email sync scope (which mailboxes) is still undecided by the owner.

## Stage 1 — Feature & Tier Matrix

| Feature / sub-product | Neutral capability need | Business Basic: verified limit | Paid add-on / higher tier | Lock-in / portability | Source | Verified |
|---|---|---|---|---|---|---|
| Exchange / Outlook | Business email and calendar | Business-class email and calendaring; custom business email | n/a | Mail export via standard protocols and Graph | Business Basic page | 2026-12-24 |
| SharePoint Online | Team document archive | SharePoint team sites included | n/a | Files downloadable; metadata in lists is platform-specific | Business Basic page | 2026-12-24 |
| OneDrive for Business | Personal file storage | Included; 1 TB cloud storage per user | n/a | Standard file formats | Business Basic page | 2026-12-24 |
| Microsoft Teams | Chat, meetings, notifications | Chat, call, and meet with Teams | n/a | Messages export limited | Business Basic page | 2026-12-24 |
| Microsoft Lists | Structured lists | Lists availability within Business Basic: `unverified` (SharePoint lists underpin team sites) | n/a | Export to CSV/Excel | n/a | 2026-12-24 |
| Microsoft Forms | Form intake | Listed among "10+ additional apps (including Bookings, Planner, Forms)" | n/a | Responses export to Excel | Business Basic page | 2026-12-24 |
| Power Automate (seeded) | Workflow automation | Microsoft 365 seeded licenses "entitle the user to create and run cloud flows with standard connectors". Premium and custom connectors: "Not included" for Microsoft 365 | Power Automate Premium, $15 user/month paid yearly: standard, premium, and custom connectors | Flow definitions are platform-specific | Licensing deep dive; Power Automate pricing | 2026-12-24 |
| Premium connector boundary | External HTTP and database calls | PostgreSQL connector: "Power Automate: Premium". SQL Server connector: "Power Automate: Premium". HTTP connector: "Power Automate: Premium" | Premium | n/a | Connector reference pages | 2026-12-24 |
| Power Platform requests | Automation throughput | Microsoft 365 licenses with Power Platform access: 6,000 requests per user per 24 hours | Higher limits with paid Power Automate licenses | n/a | Request limits | 2026-12-24 |
| Microsoft Graph API | Programmatic access to mail, files, Teams | Available; throttling is service-specific and returns `429 Too Many Requests`. A single universal quota is not published | n/a | REST, OData | Graph throttling | 2026-12-24 |
| Microsoft Entra ID | Identity and access | "Core identity and access management for up to 300 users" | n/a | OAuth 2.0 / OpenID Connect | Business Basic page | 2026-12-24 |
| Office apps | Document editing | Web and mobile versions only | Business Standard adds desktop apps | OOXML files are portable | Business Basic page | 2026-12-24 |

## Stage 2 — C4 Disposition

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| Exchange / Outlook | `adopt` | Microsoft 365 | Primary mailbox for owner and staff; raw email stays here | Mailbox scope for automated sync undecided |
| SharePoint Online | `adopt` | Microsoft 365 | Archive for raw documents and confidential bodies | None found |
| OneDrive for Business | `bridge` | SharePoint (archive) | Personal working files; shared records are filed to SharePoint | None found |
| Microsoft Teams | `bridge` | Linear (tasks), Git (records) | Notification and discussion channel only; not a record store | None found |
| Power Automate (standard connectors) | `adopt` | Microsoft 365 flows (execution only) | Outlook to SharePoint archiving and Teams notifications with included connectors | 6,000 requests per user per 24 hours |
| Power Automate premium connectors (HTTP, PostgreSQL, SQL Server) and custom connectors | `reject` | GitHub Actions or Cloudflare Workers for external HTTP | Not included with Microsoft 365; needs Power Automate Premium | Upgrade trigger only |
| Microsoft Graph API | `bridge` | Source system | Read/sync transport for mail and files when a connector is approved | Throttling; honor `Retry-After` |
| Microsoft Lists | `reject` | `registry/` and `registers/` in Git; Neon later | Would become a second editable store for entities and opportunities | n/a |
| Microsoft Forms | `defer` | n/a | Possible intake channel later; no current need | n/a |
| Microsoft Entra ID | `bridge` | Entra ID (identity only) | Sign-in, app registrations, and least-privilege Graph permissions | Up to 300 users |
| Office web/mobile apps | `adopt` | Microsoft 365 / SharePoint files | Editing documents stored in the archive | Desktop apps need Business Standard |

### Disposition summary

- **Adopt:** Exchange/Outlook; SharePoint Online; Power Automate with standard connectors; Office web/mobile apps.
- **Bridge:** OneDrive; Teams; Microsoft Graph API; Entra ID.
- **Defer:** Forms.
- **Reject:** Lists (dual store); premium/custom Power Automate connectors (not included; external calls go through GitHub Actions or Cloudflare Workers).

## Stage 3 — EIP Integration Contracts

| Feature | Mechanism | Direction | Data classes & highest confidentiality tier | Auth / credential pointer | Rate / quota limits | Failure / retry fallback |
|---|---|---|---|---|---|---|
| Exchange / Outlook | `oauth_app` (Graph) or standard connector | `inbound` | Raw email stays in Microsoft 365, including `Confidential-NDA` / `Restricted`; only derived `Public`/`Internal` notes may reach Git | Entra app registration or connector authorization; vault pointer | Graph throttling, service-specific | Retry with backoff; unprocessed mail stays in the mailbox |
| SharePoint Online | `file_sync` | `bidirectional` | Raw documents and confidential bodies stay in SharePoint | Connector authorization or Graph app; vault pointer | `unverified` | Keep the original file; re-run sync |
| OneDrive | `file_sync` | `inbound` | Working files; move shared records to SharePoint | User authorization | `unverified` | Manual filing |
| Teams | `webhook_event` (standard Teams connector post) | `outbound` | Notifications with IDs and `Internal` summaries only | Connector authorization | `unverified` | Fall back to email notification |
| Power Automate (standard) | `scheduled_batch` or trigger-based flow | `inbound` | Email and file metadata; raw content stays in Microsoft 365 | Flow connection credentials held by Microsoft 365 | 6,000 requests per user per 24 hours | Flow run history; rerun failed runs |
| Microsoft Graph API | `rest_graphql_api` | `bidirectional` | Same as the source service; confidential bodies never copied to Git | Entra app with least-privilege permissions; secret in vault | Service-specific throttling | Honor `429` and `Retry-After`; retry later |
| Entra ID | `oauth_app` | `inbound` | Identity and permission metadata | App registration; client secret or certificate in vault | `unverified` | Fail closed; no anonymous access |

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability 25%, Security & isolation 20%, AI/MCP & API 15%, Simplicity 15%. Scores 0 to 5. Proposed for owner review; no `DEC-*` record created.

### Capability: raw document and confidential-body archive

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| SharePoint Online | 5 | 3 | 5 | 4 | 4 | 4.20 |
| GitHub repository | 4 | 5 | 3 | 4 | 4 | 4.05 |
| Cloudflare R2 | 4 | 4 | 4 | 3 | 3 | 3.70 |

SharePoint 5×0.25 + 3×0.25 + 5×0.20 + 4×0.15 + 4×0.15 = 4.20. GitHub 4×0.25 + 5×0.25 + 3×0.20 + 4×0.15 + 4×0.15 = 4.05. R2 4×0.25 + 4×0.25 + 4×0.20 + 3×0.15 + 3×0.15 = 3.70.

Outcome: SharePoint keeps raw and confidential documents. Git scores close but loses on security because confidential bodies must not enter Git. This matches `catalog/storage-routing.yaml`.

### Capability: Microsoft 365 email and file automation

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Power Automate (standard connectors) | 5 | 2 | 4 | 3 | 5 | 3.75 |
| GitHub Actions | 4 | 3 | 4 | 4 | 3 | 3.60 |
| Cloudflare Workers | 4 | 3 | 4 | 4 | 3 | 3.60 |

Power Automate 5×0.25 + 2×0.25 + 4×0.20 + 3×0.15 + 5×0.15 = 3.75. GitHub Actions and Cloudflare Workers each 4×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 3×0.15 = 3.60.

Outcome: Power Automate with standard connectors handles Microsoft 365-native flows. GitHub Actions keeps repository CI. Cloudflare Workers handles external webhooks. Premium connectors are not needed for this split.

### Decision records and catalog updates

- Outcomes confirm existing routing; no `DEC-*` record created.
- `catalog/platform-capabilities.yaml`: Power Automate entry now names the PostgreSQL connector as Premium alongside HTTP and SQL Server, with source URLs.

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| A required flow needs HTTP, PostgreSQL, SQL Server, or a custom connector and cannot be moved to GitHub Actions or Cloudflare Workers | Flow design review | Propose Power Automate Premium ($15 user/month paid yearly) for owner approval |
| Power Platform requests regularly approach 6,000 per user per 24 hours | Power Platform admin reports | Reduce flow frequency or batch |
| Staff need desktop Office apps | Owner request | Consider Business Standard |

## Next review

- 2027-03-24, or when the mailbox sync scope is decided or licensing changes.
