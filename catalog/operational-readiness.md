# Operational readiness and architecture index

## Authority and precedence
Owner-approved decisions and security approvals govern sensitive actions; platform-native permissions remain authoritative. AGENTS.md defines startup; storage-routing.yaml defines data authority; platform-integrations.yaml defines action owners and loop guards. Domain policies and skills refine these rules but cannot override them. Conflicts stop the affected action and are escalated to the owner. Company IDs are business attribution, not human tenants. No duplicate IAM; targeted verification of existing controls is permitted for affected security work.

## Capability lifecycle
Defined: documented requirements. Implemented: code or configuration exists. Validated: reproducible test evidence. Configured: owner confirms platform setup. Operational: actual workflow outcome recorded. Deferred: intentionally postponed. Deprecated: replaced. Record evidence, date, scope and source; never infer operational from a design or a connector listing. Legacy setup_status fields remain compatible; active is a reported configuration claim, not proof of operational execution.

## Execution and evidence matrix
| Capability | Authority / executor | Evidence / maturity |
|---|---|---|
| Policy and registry | GitHub / owner-approved PR | Validated by repository CI; see `state/current.md` for observed baseline |
| SQL schema v15 | GitHub / disposable PostgreSQL CI; live Neon production | Repository validation and live deployment are separate observations; see `state/current.md` and `db/README.md`. |
| Raw documents | SharePoint / owner-authorized flow | Defined; mailbox scope pending |
| Work tracking | Linear / native connector or owner-authorized agent | Operational for issue updates; native automatic sync not established |
| CRM | HubSpot / authorized connector | Defined; workflow execution not demonstrated |
| Derived intelligence | Neon / designated Actions or Worker job | Defined; sync configuration pending |
| Approval gateway | `runtime/guardrails/approval_gateway.py` | Simulation only; signed receipt verification, atomic replay/audit and key lifecycle merged; owner operational acceptance and recovery rehearsal tracked in PHA-100. No deployed issuer, verifier or live executor. |
| AI evaluation | evals/ / `scripts/run_evals.py` | Implemented deterministic replay in CI; live-model evaluation remains opt-in and is not executed in offline CI |
| Alerts and dashboards | Cloudflare / authorized Worker | Defined; publication approval pending |

## Synchronization acceptance contract
One authoritative writer per data class. Use canonical ID and source revision as idempotency key; persist checkpoints only after successful writes. Retry transient errors with bounded backoff; quarantine permanent failures and conflicts. Preserve source timestamps and confidentiality. No destructive propagation without owner approval. Record run ID, counts, errors and reconciliation outcome. Demonstrate replay without duplicates using disposable fixtures before activation.

## Business onboarding
Start with owner-confirmed operating companies, then buyers, suppliers, products, people and roles, opportunities, projects, decisions and forecasts. Use canonical registries and existing schemas; resolve aliases before creation; record provenance, effective dates and confidentiality. Never invent records or place restricted raw documents in Git. Validate proposed records and review via PR. Empty registries are intentional until evidence is supplied.

## Evidence and next steps
See `state/current.md` for the current operational snapshot, `state/handoff-log.md` and Git history for dated evidence, and Linear for issue status. This index defines capability maturity rather than duplicating live status.

## AI runtime delivery
See [AI runtime architecture and delivery roadmap](ai-runtime-roadmap.md) for incremental implementation packages and acceptance evidence. Roadmap entries are defined, not operational, until validated and configured.

The Semantic Backbone is a logical end-to-end intelligence architecture, not a claim that all runtime work packages are deployed. Use the synthetic end-to-end acceptance scenario in the runtime roadmap to test the complete chain; retain evidence per stage, and record authorization and actual outcome separately from deterministic tests. The repository is the governing artifact store, not a replacement for canonical data-class authorities.
