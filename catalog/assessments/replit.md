---
platform_id: PLAT-REPLIT
platform_name: Replit
current_plan: "Not in use; deprecated in this hub. Starter (free) is closed to new builders; Core is paid"
assessed_at: 2026-12-24
next_review_at: 2027-03-24
status: complete
sources:
  - "https://replit.com/pricing (verified 2026-12-24)"
  - "https://docs.replit.com/billing/plans/starter-plan (verified 2026-12-24)"
  - "https://docs.replit.com/billing/plans/replit-core (verified 2026-12-24)"
  - "https://docs.replit.com/cloud-services/deployments/about-deployments (verified 2026-12-24)"
  - "https://docs.replit.com/billing/deployment-pricing (verified 2026-12-24)"
  - "https://docs.replit.com/cloud-services/deployments/scheduled-deployments (verified 2026-12-24)"
  - "https://docs.replit.com/cloud-services/storage-and-databases/sql-database (verified 2026-12-24)"
  - "https://docs.replit.com/cloud-services/storage-and-databases/object-storage (verified 2026-12-24)"
  - "https://docs.replit.com/help/projects-and-files (verified 2026-12-24)"
---

# Platform Assessment: Replit

Method: `frameworks/platform-assessment.md`. On-demand reference; not loaded at cold-start boot.

## Baseline

- Replit is recorded as deprecated in this hub; Cloudflare Pages replaced it for dashboards (`catalog/platforms.md`).
- Starter (free) "is no longer available to new builders" as of November 2026. Eligible new users can try a 3-day free trial of Core. Core costs $20/month, or $18/month billed annually.

## Stage 1 — Feature & Tier Matrix

| Feature / sub-product | Neutral capability need | Starter (legacy free): verified limit | Core | Lock-in / portability | Source | Verified |
|---|---|---|---|---|---|---|
| Plan availability | Access | Closed to new builders since November 2026 | Paid | n/a | Starter plan | 2026-12-24 |
| Projects and privacy | Development workspace | "New Replit projects are private." Apps in a personal workspace default to Public when published | Same | Projects export to GitHub or zip | Projects and files | 2026-12-24 |
| Published apps | Hosting | Starter: "1 (30-day)" published app, with "Made with Replit" badge | Unlimited published apps; badge removal | Snapshot-based publishing | Core comparison | 2026-12-24 |
| Deployment types | Static, Autoscale, Reserved VM, Scheduled hosting | Plan availability of each type on Starter: `unverified`. Publishing costs are "deducted from your monthly credits" on Core and Pro | Usage-based from monthly credits | Platform hosting | Publishing; publishing costs | 2026-12-24 |
| Scheduled Deployment | Scheduled jobs | Plan availability: `unverified`. Each run stops when it finishes or reaches its time limit, up to 24 hours; runs from its own project | Same | Code portable | Scheduled deployments | 2026-12-24 |
| Development compute limits | Dev-time resources | Exact dev-time or compute limits: `unverified` | `unverified` | n/a | n/a | 2026-12-24 |
| Built-in SQL database | Relational storage | "Each Replit App includes 20GB of free development database storage"; production database uses monthly credits on Starter ("Databases (Production)") | Monthly credits | SQL; development database was hosted on Neon before 2025-12-04 | Database; Starter plan | 2026-12-24 |
| App Storage (object storage) | File storage | Starter monthly credits can be used for object storage. Buckets are always private | Monthly credits | Google Cloud Storage backed | Starter plan; object storage | 2026-12-24 |
| GitHub sync | Source control sync | Git tool connects a repository; auto-sync gives two-way syncing. Plan gating: `unverified` | Same | Standard Git | Projects and files | 2026-12-24 |
| Replit Agent credits | AI-assisted building | Limited Free Mode allowance. Pricing lists Core with "Up to 30 hours of chat on Free Mode" | $20 towards more powerful models (Core) | Assistant-specific | Starter plan; pricing | 2026-12-24 |
| Third-party connectors | External integrations | Require Core | Included | n/a | Starter plan | 2026-12-24 |
| Published app access control | Private apps | Access controls "Available only for Pro and Enterprise members" | Password/private options: Pro | n/a | Publishing | 2026-12-24 |

## Stage 2 — C4 Disposition

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| Replit as a platform | `reject` | Cloudflare Pages, GitHub Actions, Neon, SharePoint | Deprecated; free Starter closed to new builders; paid Core duplicates existing tiers | n/a |
| Development workspace | `defer` | Local or agent environments; GitHub Codespaces deferred | Only if a browser IDE is needed and free options are insufficient | Paid |
| Published apps / deployments | `reject` | Cloudflare Pages/Workers | Starter app lasts 30 days; Core is paid | n/a |
| Scheduled Deployment | `reject` | GitHub Actions; Cloudflare Cron Triggers | Paid usage; existing schedulers suffice | n/a |
| Built-in SQL database | `reject` | Neon | Would create a second structured database | n/a |
| App Storage | `reject` | SharePoint | Would create a second file archive | n/a |
| GitHub sync | `bridge` | GitHub | Only relevant if Replit were used; GitHub stays authoritative | n/a |
| Replit Agent | `reject` | Interchangeable assistants | Assistants must stay model-agnostic | n/a |

GitHub sync is listed as `bridge` only for completeness; with Replit rejected overall, no integration is active.

## Stage 3 — EIP Integration Contracts

Replit has no active `adopt` feature. The only `bridge`, GitHub sync, would use `file_sync` (bidirectional Git sync) with a GitHub authorization held outside the repository; it is not enabled and would need owner approval.

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability 25%, Security & isolation 20%, AI/MCP & API 15%, Simplicity 15%. Proposed for owner review; no `DEC-*` record created.

### Capability: prototyping and scheduled scrapers / automations

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| GitHub Actions | 4 | 4 | 4 | 4 | 4 | 4.00 |
| Cloudflare Workers / Cron Triggers | 5 | 3 | 4 | 4 | 4 | 4.00 |
| Replit (Core, paid) | 2 | 3 | 3 | 3 | 4 | 2.90 |

GitHub Actions 4×0.25 + 4×0.25 + 4×0.20 + 4×0.15 + 4×0.15 = 4.00. Cloudflare 5×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 4×0.15 = 4.00. Replit 2×0.25 + 3×0.25 + 3×0.20 + 3×0.15 + 4×0.15 = 2.90.

Outcome: GitHub Actions handles scheduled batches and heavier jobs; Cloudflare handles lightweight scheduled monitors. Note that Vercel's fair use guidelines list scrapers as never fair use, which is another reason not to place scrapers there. Replit stays deprecated.

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| A prototyping need cannot be met by GitHub Codespaces, local environments, or Cloudflare | Design review | Re-evaluate Replit Core only with owner approval |
| Replit reopens a free plan for new builders | Replit pricing and docs | Re-assess, still checking overlap with Neon and SharePoint |

## Next review

- 2027-03-24, or if Replit plan availability changes.
