---
platform_id: PLAT-NEON
platform_name: Neon (Serverless Postgres + pgvector)
current_plan: "Free plan (chosen primary database; provisioning deferred)"
assessed_at: 2026-12-24
next_review_at: 2027-03-24
status: complete
sources:
  - "https://neon.com/pricing (page last updated 2026-12-23; verified 2026-12-24)"
  - "https://neon.com/docs/connect/connection-pooling (verified 2026-12-24)"
  - "https://neon.com/docs/ai/neon-mcp-server (verified 2026-12-24)"
  - "https://neon.com/docs/data-api/get-started (verified 2026-12-24)"
  - "https://neon.com/docs/guides/row-level-security (verified 2026-12-24)"
---

# Platform Assessment: Neon

Method: `frameworks/platform-assessment.md`. On-demand reference; not loaded at cold-start boot.

## Baseline

- Plan: Neon Free. Status: selected as the primary structured database; provisioning deferred until the owner is ready (`db/README.md`).
- Role: sole authority for the intelligence-notes corpus and vectors, temporal events, indicators, and telemetry (`catalog/storage-routing.yaml`). Git stays authoritative for policies, registries, and registers; Neon mirrors them one way when live.

## Stage 1 — Feature & Tier Matrix

| Feature / sub-product | Neutral capability need | Free plan: verified limit | Paid plan | Lock-in / portability | Source | Verified |
|---|---|---|---|---|---|---|
| Projects | Database containers | 100 projects | Launch 100; Scale 1,000 | Standard Postgres | Pricing | 2026-12-24 |
| Compute | Query processing | 100 CU-hours per project per month; up to 2 CU (8 GB RAM). If used up, "its compute is suspended until the next billing period"; data is not deleted | Launch $0.106 per CU-hour, up to 16 CU; Scale $0.222 per CU-hour, up to 56 CU | Standard Postgres | Pricing | 2026-12-24 |
| Storage | Relational storage | 1 GB per project; "If a project exceeds 1 GB of Postgres storage, or your projects exceed 20 GB in total, operations that increase storage fail" | $0.35 per GB-month | `pg_dump` export | Pricing | 2026-12-24 |
| Egress | Data transfer | 5 GB per project | 500 GB per project included | n/a | Pricing | 2026-12-24 |
| Branching | Isolated copies for tests | 10 branches per project included; "Branch creation fails once a project has 10 branches" | 10 included on Launch, 25 on Scale; extra $0.002 per branch-hour | Neon-specific feature over standard data | Pricing | 2026-12-24 |
| History / instant restore | Point-in-time restore | "Up to 6 hours or 1 GB of data changes" | Launch up to 7 days; Scale up to 30 days | n/a | Pricing | 2026-12-24 |
| Snapshots and backups | Backup | 1 snapshot | 100 snapshots; scheduled daily/weekly/monthly backups | `pg_dump` alternative | Pricing | 2026-12-24 |
| Scale to zero | Idle cost control | Scales to zero "after 5 minutes when inactive"; restarts "typically within a few hundred milliseconds". Free projects are not paused for inactivity | Launch can disable scale to zero | n/a | Pricing | 2026-12-24 |
| Connection pooling | Many short connections | Built-in PgBouncer; "The pooler accepts up to 10,000 connections"; pooled host ends in `-pooler` | Same | Standard Postgres drivers | Connection pooling | 2026-12-24 |
| pgvector and extensions | Vector search | "Postgres extensions such as pgvector, PostGIS, TimescaleDB" available | Same | pgvector is open source | Pricing | 2026-12-24 |
| Row-Level Security | Tenant isolation | Standard Postgres RLS; used by `db/neon-schema.sql` v11 tenant policies | Same | Standard Postgres | RLS guide | 2026-12-24 |
| Data API | REST access over HTTP | Available on every plan. "The Data API has no permission layer of its own"; access depends entirely on grants and RLS. Not supported on Postgres 19 yet | Same | REST | Data API | 2026-12-24 |
| Neon MCP Server | Model-agnostic agent access | Available; supports OAuth or API key, read-only mode, secret redaction, project scoping, and a restricted Postgres role | Same | Open protocol | MCP server | 2026-12-24 |
| Backend extras (Object Storage, Functions, Auth, AI Gateway) | Optional backend services | Listed on Free (Object Storage 5 GB included); AI Gateway on Free needs a card and prepaid credits | Usage-based | Neon-specific | Pricing | 2026-12-24 |

## Stage 2 — C4 Disposition

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| Postgres database (structured records, corpus, telemetry) | `adopt` | Neon (for its declared data classes) | Chosen primary structured database | 1 GB per project; 100 CU-hours per project per month |
| pgvector | `adopt` | Neon | Hybrid search and embeddings next to records | Counts toward 1 GB storage |
| Row-Level Security | `adopt` | Neon | Tenant isolation between own companies, already in schema v11 | None |
| Connection pooling | `adopt` | Neon | Serverless and agent clients open many short connections | Use direct connection for migrations |
| Branching | `bridge` | Production branch | Throwaway branches for schema tests from pull requests | 10 branches per project |
| Instant restore / snapshots | `defer` | Neon | Short Free window; rely on scheduled `pg_dump` exports until needed | Up to 6 hours or 1 GB of changes; 1 snapshot |
| Scale to zero | `adopt` | Neon | Saves CU-hours between jobs; brief cold start on first query | Suspended only when monthly limits are used up |
| Data API | `defer` | Neon | No permission layer of its own; agents use Postgres connections or MCP instead | Needs correct RLS |
| Neon MCP Server | `defer` | Neon | Useful later; MCP server deployment is an open owner decision | Use read-only and redaction if enabled |
| Object Storage, Functions, Managed Auth, AI Gateway | `reject` | SharePoint (files), Cloudflare/GitHub Actions (compute) | Would duplicate existing tiers | n/a |

### Disposition summary

- **Adopt:** Postgres database; pgvector; RLS; connection pooling; scale to zero.
- **Bridge:** Branching (schema tests only).
- **Defer:** Instant restore/snapshots; Data API; Neon MCP Server.
- **Reject:** Neon backend extras that duplicate SharePoint or existing compute.

## Stage 3 — EIP Integration Contracts

| Feature | Mechanism | Direction | Data classes & highest confidentiality tier | Auth / credential pointer | Rate / quota limits | Failure / retry fallback |
|---|---|---|---|---|---|---|
| Postgres, pgvector, RLS | `cli` / SQL driver (pooled) | `bidirectional` | Intelligence notes, events, indicators, telemetry; up to `Internal` unless policy allows more | `env:DB_PRIMARY_URL` pointer; value in vault | 100 CU-hours and 1 GB per project; 5 GB egress | If compute is suspended, read the Git mirror and registers; retry next billing period or after owner decision |
| Connection pooling | `cli` / SQL driver | `bidirectional` | Same | Same pointer with `-pooler` host | 10,000 pooled connections | Direct connection for migrations |
| Branching | `rest_graphql_api` (Neon API) from GitHub Actions | `bidirectional` | Schema only; no production confidential data | Neon API key as GitHub Actions secret | 10 branches per project | Test on local PostgreSQL with pgvector |
| Scale to zero | Platform behaviour | n/a | n/a | n/a | 5 minutes idle | First query after idle retries on connection timeout |

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability 25%, Security & isolation 20%, AI/MCP & API 15%, Simplicity 15%. Proposed for owner review; no `DEC-*` record created.

### Capability: primary structured database and vector search

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Neon | 4 | 5 | 5 | 5 | 4 | 4.60 |
| Cloudflare D1 | 4 | 3 | 3 | 3 | 4 | 3.40 |
| Microsoft Lists | 4 | 2 | 3 | 2 | 4 | 3.00 |

Neon 4×0.25 + 5×0.25 + 5×0.20 + 5×0.15 + 4×0.15 = 4.60. D1 4×0.25 + 3×0.25 + 3×0.20 + 3×0.15 + 4×0.15 = 3.40. Lists 4×0.25 + 2×0.25 + 3×0.20 + 2×0.15 + 4×0.15 = 3.00.

Outcome: Neon remains the primary structured database. D1 stays for small edge data only; Lists is rejected as a record store.

### Capability: structured registers before Neon is live

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| Git registers (`registers/`) | 5 | 5 | 4 | 4 | 5 | 4.65 |
| Neon (deferred) | 4 | 5 | 5 | 5 | 3 | 4.45 |

Git 5×0.25 + 5×0.25 + 4×0.20 + 4×0.15 + 5×0.15 = 4.65. Neon 4×0.25 + 5×0.25 + 5×0.20 + 5×0.15 + 3×0.15 = 4.45.

Outcome: Git registers remain authoritative for decisions, opportunities, projects, and forecasts. When Neon is live, Git syncs one way to Neon for these classes, so there is one editable source.

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| A project regularly uses its 100 CU-hours or approaches 1 GB storage or 20 GB total | Neon usage page; failed writes | Compact embeddings, archive, or propose Launch |
| Restore needs exceed 6 hours or 1 GB of changes, or more than one snapshot is needed | Incident review | Scheduled `pg_dump` first; then consider Launch (7-day window) |
| More than 10 branches per project are needed | Branch creation failures | Delete merged PR branches; then consider paid plan |
| Always-on compute is required | Cold-start latency complaints | Consider Launch, where scale to zero can be disabled |

## Next review

- 2027-03-24, or when Neon is provisioned.
