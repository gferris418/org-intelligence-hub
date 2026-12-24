# Platform Catalog

Purpose and limits of each platform in the stack. Principle: one clean tool per tier; memory and state stay decoupled from any single AI model.

| Platform | Tier | Primary role | Status |
|---|---|---|---|
| GitHub | Free | Policy hub, Markdown knowledge mirror, version history, GitHub Actions for scheduled batches and validation, GitHub Secrets for credentials | In use (this repository, private) |
| Microsoft 365 Business Basic | Existing subscription | Outlook email sync (owner & staff), Power Automate included flows, SharePoint document archive, Teams notifications | Existing; mailbox scope for sync not yet decided |
| Neon | Free tier | Chosen primary structured relational database for canonical entities, aliases, edges, opportunities, projects, intelligence notes, decisions, and telemetry; `pgvector` for embeddings | Selected; provisioning deferred until the owner is ready (see `db/README.md`) |
| Cloudflare Workers | Free tier | Lightweight webhook receivers, scheduled web/RSS monitors, telemetry ingestion; possible future MCP server | Planned |
| Linear | Free tier | Task assignments for employees, opportunity pursuit checklists, won-project milestone tracking | Planned |
| Replit | Free / low tier | Interactive telemetry dashboard and internal utility views | Planned |

## Notes

- Neon is the confirmed primary structured database. The storage layer stays interoperable in principle: `catalog/storage-routing.yaml` maps each data class to its location, and records are plain Markdown, YAML, JSON, and SQL.
- GitHub Free, private repository: GitHub does not enforce branch protection rulesets or blocking CODEOWNERS checks for private repositories on this plan (requires GitHub Pro or a paid organization). Governance relies on the policy branch + PR workflow and the `Validate repository` CI check; see `CONTRIBUTING.md`.
- Free-tier limits and quotas change; check the provider's current terms before relying on a limit. Quota and rate-limit hits are tracked as a telemetry metric.
- AI assistants (Grok, Gemini, Claude) are interchangeable clients of this hub; none of them is the system of record.
