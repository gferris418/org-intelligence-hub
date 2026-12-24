# Platform & Stack Integration Assessment Framework

version: 1.0

On-demand framework. It is **not** loaded during the cold-start boot sequence; read it only when assessing, adding, upgrading, or retiring a platform or integration.

It turns four established practices into one repeatable workflow for evaluating any platform in the stack (for example GitHub, Microsoft 365, Neon, Cloudflare, Linear, HubSpot, Vercel, or Replit):

| Stage | Industry basis | Question answered |
|---|---|---|
| 1. Capability-based planning | TOGAF (capability-based planning) and BIZBOK (capability mapping) | What does the platform offer, which neutral capability need does each part serve, and what are the verified tier limits? |
| 2. System-of-record boundaries | C4 model (system context and containers) | Which system owns each capability, and does any feature create a second source of truth? |
| 3. Integration contracts | Enterprise Integration Patterns (EIP) | For each feature we use, how does data move, under which security and quota rules, and what happens on failure? |
| 4. Fit/gap scoring and ADR lock-in | Weighted decision matrix and Architecture Decision Records | When platforms overlap, which one wins, and is the choice recorded and reflected in the catalogs? |

The framework is multi-company, multi-country, and domain-neutral. It never relies on an assistant's memory: every fact, score, and decision is written into this repository.

## When to use it

- Adding a new platform, connector, or automation.
- Re-checking a platform after a plan, pricing, or feature change, or at its `next_review_at` date.
- Resolving overlap, for example two tools that could both hold tasks or credentials.
- Deciding whether a paid upgrade is justified.

Check the result against `policies/` before acting. Policies win over this framework. Adding a connector, platform, or automation needs owner approval (`policies/security-approvals.md`).

## Output location

Completed assessments are stored at `catalog/assessments/<platform-slug>.md`, one file per platform, written from `templates/platform-assessment.md`. The slug is the lowercase platform name (for example `github`). Machine-readable limits stay in `catalog/platform-capabilities.yaml`; the assessment explains and justifies them.

## Stage 1 — Capability-based planning (TOGAF / BIZBOK)

1. **Record the baseline.** Platform, account or tenant type, current plan, and the date of assessment.
2. **Deconstruct the platform** into discrete sub-products and features (for example repositories, CI, webhooks, security scanning, project boards).
3. **Map each feature to a neutral capability need**, expressed without vendor names where possible (for example "versioned document store", "scheduled batch execution", "task assignment"). Reuse capability IDs from `catalog/capabilities.yaml` where they exist.
4. **Document verified limits** for the current tier and the next paid tier: quotas, feature availability, and lock-in constraints (proprietary formats, export options, data residency).
5. **Cite every limit** with the official source URL and the date it was verified. If a fact cannot be verified from an official source, write `unverified` and do not use the feature as a dependency. Never guess or carry over quotas from memory.

Output: the Feature & Tier Matrix.

## Stage 2 — System-of-record boundaries (C4 model)

Treat the platform as a set of containers in the system context. Give **every** feature exactly one disposition:

| Disposition | Meaning |
|---|---|
| `adopt` | This platform is the primary owner of the capability (system of record or primary execution engine). |
| `bridge` | Used only as a connector, trigger, or transport. It does not own the data it carries. |
| `defer` | Not used now; revisit at scale, when a need appears, or on a paid tier. |
| `reject` | Not used because another primary tool owns the capability better, or it is unavailable or retired. |

Rules:

- **Zero dual-source-of-truth overlap.** Each data class has one authority, as declared in `catalog/storage-routing.yaml` (`source_of_truth`) and `frameworks/context-and-memory.md` section 5. If a feature would hold a copy that users might edit, it must be `bridge`, `defer`, or `reject`, or the conflict must be resolved by a decision.
- Every `reject` and `defer` names the reason and, for `reject`, the tool that owns the capability instead.
- Note tier limits that weaken an `adopt` (for example a control that is not enforced on the current plan) and turn them into an upgrade trigger.

Output: the C4 Disposition table.

## Stage 3 — Integration contracts (EIP)

Write one contract for every feature with disposition `adopt` or `bridge`.

| Field | Allowed values / rule |
|---|---|
| Mechanism | `mcp` \| `rest_graphql_api` \| `webhook_event` \| `scheduled_batch` \| `file_sync` \| `cli` \| `oauth_app` |
| Direction | `inbound` \| `outbound` \| `bidirectional` |
| Data classes and confidentiality tiers | Name the data class and the highest tier allowed. `Confidential-NDA` and `Restricted` bodies never go into Git; credentials never go into Git. |
| Auth / credential pointer | A pointer such as `env:<NAME>` or the vault entry name. Never a raw secret. |
| Rate / quota limits | Verified limits with source, or `unverified`. |
| Failure / retry fallback | What happens when the integration fails, and which component or person takes over. |

Output: the EIP Integration Contracts table.

## Stage 4 — Fit/gap scoring and ADR lock-in

Use this stage whenever two or more platforms could serve the same capability.

Score each candidate from 0 to 5 on five criteria:

| Criterion | Weight | 5 means |
|---|---|---|
| Free-tier headroom | 25% | Current free or subscribed tier covers expected use with a wide margin |
| Portability / low lock-in | 25% | Open formats, full export, easy replacement |
| Security & tenant isolation | 20% | Least privilege, isolation between companies and tenants, no secret exposure |
| AI/MCP & API interoperability | 15% | Model-agnostic access through documented APIs, MCP, or standard events |
| Operational simplicity | 15% | Little setup and maintenance for the owner and agents |

Weighted score = sum(score × weight). Record the scores and the arithmetic so the result can be checked. Scores are judgement calls grounded in the verified facts from Stage 1; say which facts drove each score.

Then:

1. **Lock consequential stack choices** in an Architecture Decision Record `registers/decisions/DEC-YYYY-NNN.md` from `templates/decision.md`, with `state: proposed` until the owner approves it. Agents do not mark decisions active on the owner's behalf.
2. **Update the catalogs** when facts or choices change: `catalog/platform-capabilities.yaml` (limits, unlocks, upgrade triggers), `catalog/platform-integrations.yaml` (integration map), and `catalog/capabilities.yaml` (capability entries and fallbacks).
3. **List upgrade and migration triggers** with the evidence that would show the trigger has happened.

## Quality checklist

- [ ] Every limit cites an official source URL and a verified date, or is marked `unverified`.
- [ ] Every feature has exactly one disposition, and every `reject` names the owning tool.
- [ ] No data class ends up with two editable sources of truth.
- [ ] Every `adopt` and `bridge` feature has an EIP contract with a credential pointer, not a secret.
- [ ] No `Confidential-NDA` or `Restricted` body, and no credential, is routed into Git.
- [ ] Overlap scorecards show weights, scores, and weighted totals.
- [ ] Consequential choices are proposed as `DEC-*` records; catalogs are updated.
- [ ] The assessment is saved at `catalog/assessments/<platform-slug>.md` and referenced from `catalog/platforms.md`.
- [ ] Content stays multi-company, multi-country, domain-neutral, and free of vendor-memory dependence.
