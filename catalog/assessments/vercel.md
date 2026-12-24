---
platform_id: PLAT-VERCEL
platform_name: Vercel
current_plan: "Not in use; assessed against the free Hobby plan"
assessed_at: 2026-12-24
next_review_at: 2027-03-24
status: complete
sources:
  - "https://vercel.com/legal/terms (verified 2026-12-24)"
  - "https://vercel.com/docs/plans/hobby (verified 2026-12-24)"
  - "https://vercel.com/docs/limits/fair-use-guidelines (verified 2026-12-24)"
  - "https://vercel.com/docs/limits (verified 2026-12-24)"
  - "https://vercel.com/docs/cron-jobs/usage-and-pricing (verified 2026-12-24)"
  - "https://vercel.com/docs/fluid-compute (verified 2026-12-24)"
  - "https://vercel.com/docs/vercel-blob/usage-and-pricing (verified 2026-12-24)"
  - "https://vercel.com/docs/global-config/global-config-limits (verified 2026-12-24)"
  - "https://vercel.com/docs/deployment-protection (verified 2026-12-24)"
  - "https://vercel.com/docs/git/vercel-for-github (verified 2026-12-24)"
  - "https://vercel.com/docs/mcp/vercel-mcp (verified 2026-12-24)"
  - "https://vercel.com/marketplace/neon (verified 2026-12-24)"
---

# Platform Assessment: Vercel

Method: `frameworks/platform-assessment.md`. On-demand reference; not loaded at cold-start boot.

## Baseline

- Vercel is not part of the current stack and has no account recorded in this repository. It is assessed against the free Hobby plan, with Pro as the paid comparison.
- Existing choices it would overlap: Cloudflare Pages/Workers for dashboards and webhooks, GitHub Actions for scheduled batches, Neon for the database, SharePoint for files.

## Stage 1 — Feature & Tier Matrix

| Feature / sub-product | Neutral capability need | Hobby (free): verified limit | Pro | Lock-in / portability | Source | Verified |
|---|---|---|---|---|---|---|
| Commercial use | Licence to run business workloads | Terms of Service: "You shall only use the Services under a Hobby plan for your personal or non-commercial use." Vercel may remove Hobby deployments "with or without notice" | Paid plan | n/a | Terms of Service | 2026-12-24 |
| Hosting and bandwidth | Static and web app hosting | Fast Data Transfer first 100 GB; Fast Origin Transfer first 10 GB; CDN requests first 1,000,000; 200 projects; 100 deployments per day; 1 concurrent deployment; 45 min build per deployment | 6,000 deployments per day; up to 500 concurrent deployments | Framework apps are portable; Vercel configuration is platform-specific | Hobby plan; Limits | 2026-12-24 |
| Functions (Fluid Compute) | Server-side request handling | Active CPU 4 CPU-hrs; Provisioned Memory 360 GB-hrs; Function invocations first 1,000,000; maximum duration 300s | Default 300s, configurable up to 800s; extended 1800s (beta) | Runtime code portable; platform APIs specific | Hobby plan; Fluid compute | 2026-12-24 |
| Usage overage | Continuity | "In most cases, if you exceed your usage limits on the Hobby plan, you will have to wait until 30 days have passed before you can use the feature again." | Pay as you go | n/a | Hobby plan | 2026-12-24 |
| Fair use | Allowed workloads | "Never fair use" includes "Scrapers", proxies and VPNs | Same | n/a | Fair use guidelines | 2026-12-24 |
| Cron Jobs | Scheduled jobs | 100 cron jobs per project; minimum interval once per day; runs "within the scheduled UTC hour". More frequent expressions fail deployment. Cron Jobs are marked legacy and will migrate to Schedules | Once per minute | Cron syntax standard | Cron usage and pricing | 2026-12-24 |
| Blob | Object storage | 1 GB/month storage; first 10,000 simple operations; first 2,000 advanced operations; first 10 GB data transfer | Usage-based | Platform API | Blob pricing | 2026-12-24 |
| Global Config | Small config store | 1 store; 1 MB; 10,000 items; first 50,000 reads; first 250 writes; backups 7 days | Unlimited stores; backups 90 days | Platform API | Global Config limits | 2026-12-24 |
| Marketplace (Neon) | Database provisioning | Neon integration: "Plans starting at $0"; billing managed through Vercel for a new Neon account | Same | Neon remains standard Postgres | Marketplace Neon | 2026-12-24 |
| Deployment Protection | Access control | "Vercel Authentication for preview and production deployments, Deployment Protection Exceptions, and Shareable Links" | Adds Password Protection for $20 per month per protected project | n/a | Hobby plan | 2026-12-24 |
| GitHub integration | Deploy on push and PR previews | GitHub App deploys commits and creates deployments for each pull request | Same | Standard Git source | Vercel for GitHub | 2026-12-24 |
| CLI | Command-line deploys | Available; CLI source upload limited to 100 MB on Hobby | 1 GB | n/a | Limits; CLI | 2026-12-24 |
| Vercel MCP | Model-agnostic agent access | "Vercel MCP is available on all plans"; remote MCP with OAuth at `https://mcp.vercel.com`. The Grok Bot Vercel connector currently needs authentication | Same | Open protocol | Vercel MCP | 2026-12-24 |

## Stage 2 — C4 Disposition

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| Vercel as a platform for this hub | `reject` (Hobby) / `defer` (Pro) | Cloudflare Pages/Workers | Hobby is limited to personal or non-commercial use, which does not fit multi-company commercial operations; Cloudflare covers dashboards and webhooks on its free tier | Pro would be a paid decision |
| Hosting and bandwidth | `reject` | Cloudflare Pages | Same role already assigned | Hobby commercial restriction |
| Functions | `reject` | Cloudflare Workers; GitHub Actions for heavier jobs | Overlap with adopted compute | Hobby pauses up to 30 days after exceeding usage |
| Cron Jobs | `reject` | Cloudflare Cron Triggers; GitHub Actions schedules | Hobby runs at most once per day | Legacy feature |
| Blob | `reject` | SharePoint (documents); Cloudflare R2 deferred | Would add another file store | n/a |
| Global Config | `reject` | Git (`catalog/`) | Configuration lives in versioned files | n/a |
| Marketplace (Neon) | `defer` | Neon directly | Neon can be provisioned directly; routing billing through Vercel adds a dependency | n/a |
| Deployment Protection | `defer` | Cloudflare Access | Only relevant if Vercel is adopted | n/a |
| GitHub integration | `defer` | GitHub | Only relevant if Vercel is adopted | n/a |
| CLI / MCP | `defer` | n/a | Connector needs authentication; no Vercel projects exist | n/a |

### Disposition summary

- **Adopt:** none.
- **Bridge:** none.
- **Defer:** Pro plan as a whole; Marketplace Neon; Deployment Protection; GitHub integration; CLI/MCP.
- **Reject:** Hobby for commercial use; hosting; Functions; Cron Jobs; Blob; Global Config.

## Stage 3 — EIP Integration Contracts

No feature is `adopt` or `bridge`, so there are no active integration contracts. If Pro were adopted later, contracts would be written for the GitHub integration (`webhook_event`, inbound deploys), Functions (`webhook_event` or `scheduled_batch`), and MCP (`mcp`, OAuth), with secrets kept as vault pointers.

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability 25%, Security & isolation 20%, AI/MCP & API 15%, Simplicity 15%. Proposed for owner review; no `DEC-*` record created.

### Capability: dashboards and lightweight web apps

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Cloudflare Pages/Workers | 5 | 3 | 4 | 4 | 4 | 4.00 |
| Vercel Hobby | 1 | 3 | 4 | 4 | 4 | 3.00 |
| Vercel Pro (paid) | 3 | 3 | 4 | 4 | 4 | 3.50 |

Cloudflare 5×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 4×0.15 = 4.00. Vercel Hobby 1×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 4×0.15 = 3.00. Vercel Pro 3×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 4×0.15 = 3.50.

Vercel Hobby scores 1 on free-tier headroom because the commercial-use restriction makes its free allowance unusable for this hub's commercial work, regardless of its size.

Outcome: Cloudflare Pages/Workers stays the dashboard and edge tier. Vercel is not added.

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| A web app needs a framework feature Cloudflare Pages/Workers cannot provide | Design review | Evaluate Vercel Pro (paid), never Hobby, for commercial use |
| Cloudflare Pages build or Workers limits are regularly exceeded | Cloudflare usage | Optimise first; then compare paid tiers |
| Vercel changes Hobby terms to allow commercial use | Terms of Service | Re-assess Hobby |

## Next review

- 2027-03-24, or if Vercel terms or the dashboard tier change.
