# Operational readiness and architecture index

## Authority and precedence
Owner-approved decisions and security approvals govern sensitive actions; platform-native permissions remain authoritative. AGENTS.md defines startup; storage-routing.yaml defines data authority; platform-integrations.yaml defines action owners and loop guards. Domain policies and skills refine these rules but cannot override them. Conflicts stop the affected action and are escalated to the owner. Company IDs are business attribution, not human tenants. No custom IAM or live access audit.

## Capability lifecycle
Defined: documented requirements. Implemented: code or configuration exists. Validated: reproducible test evidence. Configured: owner confirms platform setup. Operational: actual workflow outcome recorded. Deferred: intentionally postponed. Deprecated: replaced. Record evidence, date, scope and source; never infer operational from a design or a connector listing. Legacy setup_status fields remain compatible; active is a reported configuration claim, not proof of operational execution.

## Execution and evidence matrix
| Capability | Authority / executor | Evidence / maturity |
|---|---|---|
| Policy and registry | GitHub / owner-approved PR | Validated: main b240d9a CI 51648140199 |
| SQL schema v15 | GitHub / disposable PostgreSQL CI; live Neon production | Repository: validated on `main` @ `ab3c3f1`. Live: independently verified schema v15 on 2026-12-25 03:54 UTC / 09:54 UTC+6. Record the two separately (PHA-56 / AUD006). |
| Raw documents | SharePoint / owner-authorized flow | Defined; mailbox scope pending |
| Work tracking | Linear / native connector or owner-authorized agent | Operational for issue updates; native automatic sync not established |
| CRM | HubSpot / authorized connector | Defined; workflow execution not demonstrated |
| Derived intelligence | Neon / designated Actions or Worker job | Defined; sync configuration pending |
| AI evaluation | evals/ / `scripts/run_evals.py` | Proposed on this branch: deterministic executable replay in CI; live-model evaluation remains opt-in and is not executed in offline CI |
| Alerts and dashboards | Cloudflare / authorized Worker | Defined; publication approval pending |

## Synchronization acceptance contract
One authoritative writer per data class. Use canonical ID and source revision as idempotency key; persist checkpoints only after successful writes. Retry transient errors with bounded backoff; quarantine permanent failures and conflicts. Preserve source timestamps and confidentiality. No destructive propagation without owner approval. Record run ID, counts, errors and reconciliation outcome. Demonstrate replay without duplicates using disposable fixtures before activation.

## Business onboarding
Start with owner-confirmed operating companies, then buyers, suppliers, products, people and roles, opportunities, projects, decisions and forecasts. Use canonical registries and existing schemas; resolve aliases before creation; record provenance, effective dates and confidentiality. Never invent records or place restricted raw documents in Git. Validate proposed records and review via PR. Empty registries are intentional until evidence is supplied.

## Evidence and next steps
PR #30 merged at b240d9a; post-merge CI passed (51648140199). Owner-supplied local analysis reports 17 repository checks and 34 helper tests passing; not independently rerun here. Historical cascade branch `policy/cascade-hierarchy-learning` (tip `d9000d7`) is already merged into `main` (included in PR #11, merge `1e5b2de`); no unmerged cascade commits remain. All 33 non-`main` branches were checked on 2026-12-25: 32 tips are in `main` history, and `fix/audit-hardening` (`7a577b9`) holds only post-merge commits recovered by PR #30 or superseded by PRs #28–#29. Supply-chain pinning, full-history secret scanning, approval execution and AI replay remain tracked in Linear. No live access verification or deployment required by this document.

## AI runtime delivery
See [AI runtime architecture and delivery roadmap](ai-runtime-roadmap.md) for incremental implementation packages and acceptance evidence. Roadmap entries are defined, not operational, until validated and configured.
