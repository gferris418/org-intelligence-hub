---
platform_id: PLAT-CLOUDFLARE
platform_name: Cloudflare (Workers, Pages, storage, Zero Trust)
current_plan: "Workers Free (planned; nothing deployed)"
assessed_at: 2026-12-24
next_review_at: 2027-03-24
status: complete
sources:
  - "https://developers.cloudflare.com/workers/platform/limits/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/workers/platform/pricing/ (verified earlier 2026-12-24, catalog)"
  - "https://developers.cloudflare.com/pages/platform/limits/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/r2/pricing/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/d1/platform/limits/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/kv/platform/limits/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/queues/platform/pricing/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/queues/platform/limits/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/workflows/reference/limits/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/workflows/reference/pricing/ (verified 2026-12-24)"
  - "https://www.cloudflare.com/plans/zero-trust-services/ (verified 2026-12-24)"
  - "https://developers.cloudflare.com/ai-gateway/reference/limits/ (verified 2026-12-24)"
---

# Platform Assessment: Cloudflare

Method: `frameworks/platform-assessment.md`. On-demand reference; not loaded at cold-start boot.

## Baseline

- Plan: Workers Free. Status: planned/optional; nothing is deployed. Any deployment needs owner approval.
- Intended role: lightweight webhook receivers, scheduled web/RSS monitors, telemetry ingestion, and static dashboards (Cloudflare Pages replaced Replit).

## Stage 1 — Feature & Tier Matrix

| Feature / sub-product | Neutral capability need | Workers Free: verified limit | Workers Paid | Lock-in / portability | Source | Verified |
|---|---|---|---|---|---|---|
| Workers | Edge request handling | 100,000 requests/day; 10 ms CPU time; 50 subrequests per request; 128 MB memory; 100 Workers | Minimum $5/month; 10 million requests/month included; CPU up to 5 minutes | Workers runtime APIs are platform-specific; logic can be plain JS/TS | Workers limits; pricing | 2026-12-24 |
| Cron Triggers | Scheduled jobs | 5 Cron Triggers per account; 10 ms CPU per invocation; 15 min wall time | 1,000 per account | Cron syntax is standard | Workers limits | 2026-12-24 |
| Pages | Static site hosting | Up to 20,000 files per site on Free; 500 builds per month (catalog) | Higher file counts | Static assets portable | Pages limits; catalog | 2026-12-24 |
| R2 | Object storage | 10 GB-month storage/month; 1 million Class A and 10 million Class B operations/month; egress free. Free tier applies to Standard storage only | Pay per use beyond free amounts | S3-compatible API | R2 pricing | 2026-12-24 |
| D1 | Edge SQL database | 10 databases; 500 MB per database; 5 GB per account; 7-day Time Travel; 1,000 queries per Worker invocation | 10 GB per database; 30-day Time Travel | SQLite dialect | D1 limits | 2026-12-24 |
| Workers KV | Key-value cache | 100,000 reads/day; 1,000 writes/day; 1 GB storage; 1 write per second to the same key | Unlimited reads/writes within included amounts | Platform API | KV limits | 2026-12-24 |
| Queues | Asynchronous buffering | 10,000 operations/day included; message retention 24 hours (non-configurable); 128 KB message size | 1,000,000 operations/month included; retention 4 days default, up to 14 days | Platform API | Queues pricing; limits | 2026-12-24 |
| Workflows | Durable multi-step jobs | 10 ms compute per step; 1,024 steps per Workflow; 3,000 steps/day; 100,000 executions/day shared with Workers; 100 concurrent instances; 1 GB-month storage; completed state kept 3 days | 30 s default compute per step; 10,000 steps | Platform API | Workflows limits; pricing | 2026-12-24 |
| Access / Zero Trust | Access control for internal sites | Zero Trust Free plan: $0, "Best for teams under 50 users" | Pay-as-you-go $7/user/month | Standard identity integrations | Zero Trust plans | 2026-12-24 |
| AI Gateway | Model request proxy, caching, logs | 10 gateways per account; 100,000 logs stored per account | 20 gateways; 10 million logs per gateway | Provider-agnostic proxy | AI Gateway limits | 2026-12-24 |

## Stage 2 — C4 Disposition

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| Workers (webhook receivers, ingestion) | `adopt` | Source systems; results land in Neon or Git | Planned edge entry point for events | 10 ms CPU: keep parsing light |
| Cron Triggers | `adopt` | Scheduler only | Scheduled monitors within 5 triggers | 5 per account; 10 ms CPU |
| Pages | `adopt` | Git (dashboard source) | Static internal dashboards | Must sit behind access control before internal data is shown |
| R2 | `defer` | SharePoint (document archive) | Useful later for large exports or telemetry archives | 10 GB-month free |
| D1 | `reject` | Neon | Would create a second structured database | n/a |
| Workers KV | `defer` | n/a | Cache or small state only if a Worker needs it | 1,000 writes/day |
| Queues | `defer` | n/a | Needed only when event volume exceeds direct handling | 24-hour retention on Free |
| Workflows | `defer` | GitHub Actions (scheduled batches) | 10 ms compute per step on Free is tight | Revisit on paid plan |
| Access / Zero Trust | `bridge` | Entra ID / identity provider | Protects internal dashboards | Free under 50 users |
| AI Gateway | `defer` | n/a | Optional model proxy; assistants stay interchangeable | Free log cap |

### Disposition summary

- **Adopt:** Workers; Cron Triggers; Pages.
- **Bridge:** Access / Zero Trust.
- **Defer:** R2; KV; Queues; Workflows; AI Gateway.
- **Reject:** D1 as a record store (Neon owns structured data).

## Stage 3 — EIP Integration Contracts

| Feature | Mechanism | Direction | Data classes & highest confidentiality tier | Auth / credential pointer | Rate / quota limits | Failure / retry fallback |
|---|---|---|---|---|---|---|
| Workers webhook receivers | `webhook_event` | `inbound` | Event metadata and `Public`/`Internal` payloads; no confidential bodies or secrets | Webhook signing secret in Worker secrets; pointer only | 100,000 requests/day; 10 ms CPU | Return error so sender retries; scheduled check catches misses |
| Cron Triggers | `scheduled_batch` | `inbound` | Public source pages and feeds | Worker secrets for any API keys | 5 triggers; 10 ms CPU | Next run retries; move heavy parsing to GitHub Actions |
| Pages dashboards | `file_sync` (deploy from GitHub) | `outbound` | Telemetry summaries, `Internal`; never secrets | Cloudflare deploy token in GitHub Actions secrets | 500 builds/month | Previous deployment stays live |
| Access / Zero Trust | `oauth_app` (identity login) | `inbound` | Access decisions only | Identity provider configuration | Free under 50 users | Fail closed |

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability 25%, Security & isolation 20%, AI/MCP & API 15%, Simplicity 15%. Proposed for owner review; no `DEC-*` record created.

### Capability: webhook receivers and external scheduled monitors

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Cloudflare Workers | 5 | 3 | 4 | 4 | 4 | 4.00 |
| GitHub Actions | 4 | 3 | 4 | 4 | 3 | 3.60 |
| Power Automate (standard) | 4 | 2 | 4 | 3 | 4 | 3.35 |

Workers 5×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 4×0.15 = 4.00. GitHub Actions 4×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 3×0.15 = 3.60. Power Automate 4×0.25 + 2×0.25 + 4×0.20 + 3×0.15 + 4×0.15 = 3.35.

Outcome: Workers for webhooks and external monitors; GitHub Actions for repository CI and heavier scheduled batches; Power Automate for Microsoft 365-native flows.

### Capability: structured data store

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Neon | 4 | 5 | 5 | 5 | 4 | 4.60 |
| Cloudflare D1 | 4 | 3 | 3 | 3 | 4 | 3.40 |

Outcome: Neon owns structured data; D1 is rejected as a record store.

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| Workers or Cron Triggers regularly exceed 100,000 requests/day or hit the 10 ms CPU limit | Cloudflare analytics; `exceededCpu` errors | Move heavy work to GitHub Actions, or propose Workers Paid |
| More than 5 Cron Triggers are needed | Trigger count | Consolidate schedules or propose Workers Paid |
| R2 exceeds 10 GB-month, or Queues/Workflows limits are hit | Usage page | Review retention or propose paid plan |
| Internal dashboard needs protection and team exceeds 50 users | User count | Review Zero Trust plan |

## Next review

- 2027-03-24, or before any Cloudflare deployment.
