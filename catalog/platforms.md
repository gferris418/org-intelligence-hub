# Platform Catalog

Purpose and limits of each platform in the stack. Principle: one clean tool per tier; memory and state stay decoupled from any single AI model.

Machine-readable details (free/current capabilities, paid unlocks, upgrade triggers, sources) are in `catalog/platform-capabilities.yaml`. Agents must check that file before proposing new tools or using platform features (see `AGENTS.md` and `policies/agent-operations.md`).

Cross-platform integrations that work on the free/current tier are mapped in `catalog/platform-integrations.yaml`.

| Platform | Tier | Primary role | Status |
|---|---|---|---|
| GitHub | Free | Policy hub, Markdown knowledge mirror, version history, GitHub Actions for scheduled batches and manual validation fallback, GitHub Secrets for credentials | In use (this repository, private) |
| CircleCI | Free | Routine repository validation (`validate-repository`) after GitHub Actions private-repo quota exhaustion | In use for CI (this repository, private) |
| Microsoft 365 Business Basic | Existing subscription | Outlook email sync (owner & staff), Power Automate included flows, SharePoint document archive, Teams notifications | Active subscription; automated sync scope_pending (mailbox scope not yet decided) |
| Neon | Free tier | Chosen primary structured relational database for canonical entities, aliases, edges, opportunities, projects, intelligence notes, decisions, and telemetry; `pgvector` for embeddings | Connected; live production schema v15 independently verified 2026-12-25 ~02:50 UTC / 08:50 UTC+6 (see `db/README.md` and `state/current.md`) |
| Cloudflare Workers | Free tier | Lightweight webhook receivers, scheduled web/RSS monitors, telemetry ingestion; possible future MCP server | Planned |
| Linear | Free tier | Task assignments for employees, opportunity pursuit checklists, won-project milestone tracking | Connected |
| Replit | Paid (Core); no free plan for new builders | Formerly considered for an interactive telemetry dashboard and internal utility views | Deprecated: replaced by Cloudflare Pages (`github-to-cloudflare-dashboard`) |
| HubSpot | Connected CRM connector | CRM application; hub workflows, data mapping, and sync rules not yet documented | Connected |
| X (public data plugin) | Connected plugin | Public X data for research | Connected |

## Free/current tier vs paid tier (verified 2026-12-24)

Limits change. Each figure was checked on 2026-12-24 against the official pages listed in `catalog/platform-capabilities.yaml`; re-check the source before relying on a number.

| Platform | Free / current tier includes | Paid tier unlocks | Upgrade when |
|---|---|---|---|
| **GitHub** (Free, personal) | Actions: $12/month included compute for private repos (pricing page: 2,000 CI/CD minutes), 500 MB artifact storage shared with Packages, 10 GB cache per repo; public repos run standard runners free. Codespaces: 120 core hours and 15 GB-month storage per month. GitHub Apps: unlimited, fine-grained permissions. Issues & Projects included. Packages: 500 MB, 1 GB transfer/month. Dependabot included. | **Pro**: protected branches, rulesets, required reviewers and code owners in private repos; $18/month Actions compute; 180 Codespaces core hours, 20 GB-month; Pages and wikis for private repos. **Team**: similar protections plus option to buy Secret Protection. | Policy workflow is not enough and enforced protection on this private repo is needed; Actions compute or storage regularly used up; Codespaces quota regularly reached |
| **GitHub Pages** | Public repositories only on Free | Private-repository Pages with Pro/Team (site itself is public unless Enterprise Cloud) | A private-repo site is needed |
| **GitHub secret scanning** | Free for public repos; not listed for user-owned private repos on Free/Pro | Organization private repos: GitHub Secret Protection on Team/Enterprise | Secret scanning alerts are needed for this private repo (until then, rely on `scripts/validate.py` secret scan) |
| **Microsoft 365 Business Basic** (current paid plan) | Exchange/Outlook business email, OneDrive + SharePoint (1 TB per user), Teams, web/mobile Office apps, Planner/Forms. Power Automate seeded rights: cloud flows with **standard connectors** | **Power Automate Premium**: premium and custom connectors (HTTP, SQL Server), attended desktop flows. **Business Standard**: desktop Office apps. **Copilot**: paid add-on | A needed flow requires HTTP/SQL/custom connectors that GitHub Actions or Cloudflare cannot replace; request limits reached |
| **Neon** (Free) | 100 projects; 100 CU-hours per project per month; up to 2 CU; scale to zero after 5 minutes idle; 1 GB storage and 5 GB egress per project; 10 branches per project; history up to 6 hours or 1 GB of changes; 1 snapshot; `pgvector` | **Launch**: usage-based compute/storage, up to 16 CU, history up to 7 days, scheduled backups. **Scale**: up to 56 CU, history up to 30 days, SLAs, private networking | CU-hours or 1 GB storage regularly exhausted; longer restore window needed |
| **Cloudflare** (Workers Free) | Workers: 100,000 requests/day, 10 ms CPU. Cron Triggers: 5 per account. Pages: 500 builds/month. KV: 100,000 reads and 1,000 writes per day, 1 GB. D1: 10 databases, 500 MB each, 5 GB total, 7-day Time Travel. R2: 10 GB-month, 1M Class A / 10M Class B operations, free egress. Tunnel: outbound-only connections; Zero Trust Free plan $0 up to 50 users | **Workers Paid** (from $5/month): 10M requests/month, CPU up to 5 minutes, 1,000 Cron Triggers, larger D1 limits | Requests/day, CPU time, or Cron Trigger count regularly exceeded; storage limits approached |
| **Linear** (Free) | Unlimited members; 250 issues; 2 teams; 10 MB file uploads; API and webhooks; MCP access; GitHub issue sync | **Basic**: unlimited issues, 5 teams. **Business**: unlimited teams, private teams, Insights | Issues approach 250 after archiving; more than 2 teams needed |
| **Replit** | Starter is closed to new builders (November 2026); eligible new users get a 3-day Core trial | **Core**: unlimited published apps, connectors, AI integrations. **Pro**: more collaborators | A dashboard cannot be built with current free capabilities elsewhere |

## Using underused free capabilities first

- **GitHub Codespaces** — browser-based dev and testing environment with 120 free core hours per month on a personal Free account. Stop idle codespaces to save quota.
- **CircleCI** — routine CI (`validate-repository`) on pushes and pull requests. Free plan includes 30,000 credits/month for private repositories.
- **GitHub Actions** — manual `Validate repository` fallback, Neon connectivity check, and scheduled overnight batches. Keep jobs short, use standard Linux runners, and delete old artifacts (500 MB shared with Packages).
- **GitHub Apps** — scoped automation with fine-grained permissions and short-lived tokens instead of broad personal access tokens.
- **GitHub Issues & Projects, Dependabot** — included on Free for tracking and dependency alerts.
- **Cloudflare Cron Triggers, Workers, R2, D1** — zero-cost pipelines for lightweight scheduled collection, webhooks, and object storage with free egress, within the free limits above.
- **Microsoft 365 Power Automate standard flows** — Outlook → SharePoint sync and Teams notifications without premium connectors.
- **Neon branches and scale to zero** — test schema changes on a branch; idle compute scales to zero.
- **Linear free API, webhooks, and GitHub sync** — mirror active tasks only; registers stay the source of truth.

## Agent rules for platform tiers

1. Before proposing a new tool or using a platform feature, check `catalog/platform-capabilities.yaml`.
2. Exhaust Free/Current-tier capabilities first.
3. Never assume a paid-only feature is available on a free account (for example enforced branch protection on this private repository, GitHub Pages from a private repository, Power Automate premium connectors, or a free Replit plan).
4. If a paid feature is genuinely needed, name the exact `upgrade_triggers` entry and ask the owner. Purchases and plan changes always need owner approval.

## Integration blueprint

The on-demand `catalog/integration-blueprint.md` maps agent-to-platform and platform-to-platform edges, the multi-hop de-duplication rules, five end-to-end flows, and the system-of-record matrix. Every entry in `catalog/platform-integrations.yaml` declares `edge_type`, `primary_action_owner`, and `loop_guard`. Verified free-tier backups are listed under `backup_alternatives` and `do_not_adopt` in `catalog/platform-capabilities.yaml`.

## Cross-platform integrations

See `catalog/platform-integrations.yaml` for flows, constraints, and setup status.

| Integration | Platforms | Tier cost | Setup status | Use |
|---|---|---|---|---|
| `m365-to-hub` | M365 Outlook → Power Automate (standard connectors) → SharePoint → GitHub Actions / Cloudflare Workers | Free/current | Optional | Normalize emails to Markdown intelligence notes linked to canonical IDs; raw files stay in SharePoint |
| `github-to-cloudflare-dashboard` | GitHub (`main`) → Cloudflare Pages & Workers | Free/current | Optional | Auto-deployed telemetry dashboard; replaces the earlier Replit idea because Replit closed its free Starter plan to new builders |
| `github-pr-to-neon-branch` | GitHub PRs ↔ Neon branches | Free/current | Optional; isolated branch rehearsal verified, automatic PR provisioning not asserted | Isolated Postgres branch per schema PR to test `db/neon-schema.sql` before merge |
| `github-to-linear-sync` | GitHub Actions & GitHub Apps ↔ Linear | Free/current | Optional | Webhook/API sync for `OPP-*`/`PRJ-*` records, PR status, and staff tasks |
| `github-codespaces-dev` | GitHub Codespaces ↔ `scripts/validate.py` | Free/current | Ready on Free | Zero-setup browser dev environment for humans and contributors |
| `grok-to-github` | Grok → GitHub (MCP) | Free/current | Active | Agent writes branches and PRs; owner merges |
| `grok-to-linear` | Grok → Linear (MCP) | Free/current | Active | Agent reads and proposes tasks; PR-linked status belongs to the Linear GitHub integration |
| `grok-to-hubspot` | Grok → HubSpot (MCP) | Free/current | Active | Read-first CRM bridge |
| `assistants-to-github` | Claude / Gemini / Cursor → GitHub | Free/current | Active | Portable assistants boot from and write back to the repository |
| `github-to-cloudflare-workers-events` | GitHub → Cloudflare Workers | Free/current | Optional | Webhook or repository_dispatch event handling |
| `compute-to-neon` | Cloudflare Workers & GitHub Actions → Neon | Free/current | Main-only Actions connectivity verified; automated sync not activated | Pooled Postgres with RLS safeguards |
| `infisical-to-github-actions` | Infisical → GitHub Actions | Free/current | Optional | One-way CI secret sync backup |
| `cloudflare-to-alerts` | Cloudflare Workers → Teams / Telegram | Free/current | Optional | Alert delivery |

## Freshness review

- `catalog/platform-capabilities.yaml` sets `review_interval_days: 90`.
- `scripts/validate.py` prints a warning when any platform's `verified_at` is older than `review_interval_days`. The warning does not fail CI, so stale data is visible in the logs without blocking work.
- Planned monthly freshness routine: once a month, an automated check (for example a scheduled GitHub Actions workflow) re-reads the official `source_url` pages, reports changed limits or stale `verified_at` dates to the owner, and proposes updates through a branch and pull request. The routine is not scheduled yet.

## Notes

- Neon is the confirmed primary structured database. The storage layer stays interoperable in principle: `catalog/storage-routing.yaml` maps each data class to its location, and records are plain Markdown, YAML, JSON, and SQL.
- GitHub Free, private repository: GitHub does not enforce branch protection rulesets or blocking CODEOWNERS checks for private repositories on this plan (requires GitHub Pro or a paid organization). Governance relies on the policy branch + PR workflow and the CircleCI `validate-repository` CI check; see `CONTRIBUTING.md`.
- Free-tier limits and quotas change; check the provider's current terms before relying on a limit. Quota and rate-limit hits are tracked as a telemetry metric.
- AI assistants (Grok, Gemini, Claude) are interchangeable clients of this hub; none of them is the system of record.

## Platform assessments

Each platform can be assessed with the on-demand framework `frameworks/platform-assessment.md` (four stages: capability-based planning, system-of-record dispositions, integration contracts, fit/gap scoring). Completed assessments are stored in `catalog/assessments/<platform-slug>.md`.

| Platform | Assessment | Status |
|---|---|---|
| GitHub | `catalog/assessments/github.md` | Complete (2026-12-24) |
| Microsoft 365 Business Basic | `catalog/assessments/microsoft-365.md` | Complete (2026-12-24) |
| Neon | `catalog/assessments/neon.md` | Complete (2026-12-24) |
| Cloudflare | `catalog/assessments/cloudflare.md` | Complete (2026-12-24) |
| Linear | `catalog/assessments/linear.md` | Complete (2026-12-24) |
| HubSpot | `catalog/assessments/hubspot.md` | Complete (2026-12-24) |
| Vercel | `catalog/assessments/vercel.md` | Complete (2026-12-24) |
| Replit | `catalog/assessments/replit.md` | Complete (2026-12-24) |

Initial platform assessment queue: complete (8 of 8 assessments).

## Single-owner free/current-tier capability routing (PHA-82, 2026-12-25)

Use the current connected tool first; do not provision a second service for the same role unless a real limit or failure is demonstrated. The table covers the eleven canonical ports plus runtime sub-capabilities. "Free" means within current published quotas and permitted use, not unlimited or guaranteed commercial eligibility. "Current" means already authorized entitlement, not a claim that a subscription is free. The primary machine-readable platform catalogue and port adapters remain authoritative; these are routing preferences and fallback candidates, not new configured adapters.

| Capability | Preferred no-incremental-cost route | Fallback / when required |
|---|---|---|
| PORT-REPO | GitHub Free private repository | Local Git; GitLab Free candidate; no public conversion |
| PORT-DB | Neon Free PostgreSQL + pgvector | Disposable local PostgreSQL/pgvector; Supabase/Aiven/Prisma Postgres candidates, check current plans before migration |
| PORT-FILES | Existing M365 SharePoint/OneDrive; local owner storage for restricted files | Local encrypted storage; Neon Object Storage or Cloudflare R2 Standard for approved non-restricted objects only, verify region, quota and billing |
| PORT-TASKS | Linear current/free for active work | GitHub Issues/Projects; preserve task links and native IDs |
| PORT-CRM | Existing authorized HubSpot connector (verify entitlement) | Canonical Git/Neon records; HubSpot free CRM or existing catalogued alternatives only if needed |
| PORT-EMAIL | Existing M365 Outlook/Exchange | Manual owner intake; existing standard Power Automate connector; no new paid mail service |
| PORT-CHAT | Current ChatGPT/Grok sessions and existing Teams | Owner dashboard or approved Telegram bot for nonsensitive alerts |
| PORT-WORKFLOW | Python scripts, CircleCI, GitHub Actions, existing M365 standard connectors | Cloudflare Workers/Cron for lightweight authorized jobs; n8n Community self-hosted candidate under its fair-code terms (hosting not inherently free) |
| PORT-SECRETS | GitHub Secrets, platform-native credentials, existing local credential manager | Existing optional Infisical candidate; no second vault needed |
| PORT-COMPUTE | Local Python/Node; GitHub standard Actions and Codespaces within allowances | Connected Render Free for actual HTTP runtime needs; InstaBox candidate for sandbox/CI after eligibility confirmed |
| PORT-VISUALIZE | Markdown, Mermaid, Obsidian/local browser | Local Streamlit or static HTML; Cloudflare Workers/Pages only for owner-approved private access or non-sensitive public output |
| AI research and coding | Owner's existing ChatGPT, Grok and other authorized AI host sessions/connectors | Existing Gemini/Claude where available; manual handoff; do not assume subscriptions include API credits |
| Automated model inference | Defer until a real workflow needs it; local Ollama or deterministic logic where sufficient | Provider free API only if approved data use, commercial terms and quotas fit; otherwise report paid dependency and obtain approval |
| Search, embeddings and graph | PostgreSQL full-text search, pgvector, recursive SQL; existing RDFLib pilot | Local approved embedding model with licence/quality checks; no separate vector or graph service by default |
| MCP/API runtime | Native connected platform MCP; local stdio adapter when needed | Cloudflare Workers Free for scoped lightweight remote endpoint after approval; no redundant identity service |
| Document processing | Existing M365/local Python and open-source PDF/OCR tools | Local Tesseract or other approved OCR only for actual scanned content; no paid extraction service by default |
| Monitoring, logs and scheduling | GitHub Actions logs, existing telemetry, Neon and platform-native dashboards | Local OpenTelemetry instrumentation if workload justifies it; Cloudflare Cron; no separate SaaS by default |
| Development sandbox and tests | Local disposable fixtures and CircleCI Docker jobs | Codespaces allowance; GitHub Actions manual fallback; evaluate InstaBox if permitted; no GPU or persistent container by default |
| Backups and recovery | Git version history plus owner-managed local exports; Neon native branch/restore within plan | Approved scoped storage and reproducible pg_dump; do not treat Git as raw document backup or assume unlimited Neon history |
| Security and assurance | Native login, current approvals, secret-hygiene and focused regression checks | Existing manual dependency/SBOM workflow; production-scope audit when required; no paid security suite by default |

### Official quota checks (2026-12-25)

- [GitHub included usage](https://docs.github.com/en/billing/reference/product-usage-included): personal Free includes 120 Codespaces core-hours and 15 GB-month storage; private Actions has an included compute allowance. Stop idle Codespaces, avoid duplicate push/PR CI, and set owner-controlled stop-usage budgets before relying on billed overages.
- [Neon plans](https://neon.com/docs/introduction/plans): Free publishes 100 projects, 10 branches per project, 100 CU-hours/project/month, 1 GB PostgreSQL storage/project (20 GB across projects), 5 GB public transfer/project/month. [Neon Object Storage](https://neon.com/docs/storage/overview) lists 5 GB/project on Free with region and feature limitations. Prefer the existing project; no artificial quota circumvention or new storage migration.
- [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/): Free publishes 100,000 requests/day and 10 ms CPU/invocation. [R2 pricing](https://developers.cloudflare.com/r2/pricing/) has Standard storage/operation allowances; overage can be charged. Use local processing for heavy CPU. No confidential data in public dashboards.
- [Linear pricing](https://linear.app/pricing): Free lists 250 issues; verify actual workspace usage and entitlement. Prefer active issues and use GitHub Issues/Projects as an approved fallback rather than deleting history.
- [InstaBox pricing announcement](https://instabox.sh/blog/instabox-pricing) and [current changelog](https://instabox.sh/changelog): free 4 vCPU/8 GiB machine; the five-machine promotion ended 2026-12-01, current free eligibility and commercial-use terms must be checked, and new free accounts may require a payment card. Do not assume unlimited free parallel CI or commercial entitlement. Keep GitHub Actions until owner-approved plan and actual runner eligibility are confirmed.
- [OpenAI billing](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform): ChatGPT subscription and API usage are separate. Apply the same check to any AI provider rather than assuming user login grants unattended API access. [Ollama](https://docs.ollama.com/quickstart) supports local models; device capability and model licence still matter.
- [n8n documentation](https://docs.n8n.io/): self-hostable fair-code option, not a guarantee of free hosting or unrestricted licensing.

Treat quotas as planning evidence, not account balance verification. The owner controls actual plans, budgets and sign-ins. Do not add subscriptions or provision infrastructure for speculative features. If a quota is reached, pause nonessential work, use approved local/current-tier fallback, or seek owner approval for a specific paid requirement. Never rotate accounts or split work to evade vendor limits.

## Render standby runtime (PHA-83)

The owner confirmed My Workspace; read-only inventory on 2026-12-25 returned no services, Postgres, Key Value or projects. Render is connected, not deployed. PLAT-RENDER is the canonical platform alias; render_free is an optional PORT-COMPUTE adapter. GitHub, Neon and Cloudflare keep their current roles. Render Free is suitable for lightweight development HTTP APIs, FastAPI/Flask or Node prototypes, and public synthetic dashboards; do not use the Free plan for production. No separate application authentication system is required merely to register the platform. Public HTTP endpoints require appropriate access before private data is exposed.

Published Free compute: 0.1 CPU / 512 MB, 750 instance-hours per workspace/month, sleeps after 15 minutes idle, approximately one-minute wake, ephemeral disk. Bandwidth and build minutes have separate allowances and possible charges; check actual entitlement and spend settings before a deployment. Free Postgres expires after 30 days; keep Neon instead. Paid workers, cron, private services, persistent disks and usage-based Sandboxes/Workflows are not adopted. See [Free service limits](https://render.com/docs/free), [compute plans](https://render.com/docs/compute-plans) and [pricing](https://render.com/pricing).

When a real HTTP runtime requirement exists: choose the smallest free web service; prepare a version-controlled render.yaml for a narrowly scoped workload and validate it; use synthetic fixtures and minimal dependencies; retain owner approval for actual deployment and any private data access. No empty runtime scaffold, live database credential, speculative service or paid upgrade.
