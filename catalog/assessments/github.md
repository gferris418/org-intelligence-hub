---
platform_id: PLAT-GITHUB
platform_name: GitHub
current_plan: "GitHub Free (personal account gferris418); repository org-intelligence-hub is private"
assessed_at: 2026-12-24
next_review_at: 2027-03-24
status: complete
sources:
  - "https://docs.github.com/en/get-started/learning-about-github/githubs-plans (verified 2026-12-24)"
  - "https://docs.github.com/en/billing/reference/product-usage-included (verified 2026-12-24)"
  - "https://docs.github.com/en/billing/concepts/product-billing/github-actions (verified 2026-12-24)"
  - "https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments (verified 2026-12-24)"
  - "https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments (verified 2026-12-24)"
  - "https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows (verified 2026-12-24)"
  - "https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning (verified 2026-12-24)"
  - "https://docs.github.com/en/code-security/concepts/secret-security/push-protection (verified 2026-12-24)"
  - "https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis (verified 2026-12-24)"
  - "https://docs.github.com/en/copilot/how-tos/provide-context/use-mcp/use-the-github-mcp-server (verified 2026-12-24)"
  - "https://blog.github.com/changelog/2026-07-30-github-models-is-now-retired/ (verified 2026-12-24)"
---

# Platform Assessment: GitHub

Method: `frameworks/platform-assessment.md`. This is the first completed platform assessment. It is on-demand reference material and is not loaded at cold-start boot.

## Baseline

- Account: personal account `gferris418` on GitHub Free.
- Repository: `org-intelligence-hub`, private.
- Role in the ecosystem: policy and context hub, Markdown knowledge, version history, pull-request review, and CI validation. Authority per data class is declared in `catalog/storage-routing.yaml`.
- Assessed on 2026-12-24. Plan limits can change; re-check the sources before relying on a number.

## Stage 1 — Feature & Tier Matrix

All rows were checked against official GitHub documentation on 2026-12-24. "Plans" means https://docs.github.com/en/get-started/learning-about-github/githubs-plans; "Included usage" means https://docs.github.com/en/billing/reference/product-usage-included.

| Feature / sub-product | Neutral capability need | Current tier (Free, private repo): verified limit | Next paid tier | Lock-in / portability | Source | Verified |
|---|---|---|---|---|---|---|
| Repositories | Versioned document and configuration store | Unlimited public and private repositories; private repositories have a limited feature set on Free | Pro adds private-repo collaboration controls | Standard Git; a full clone holds complete history | Plans | 2026-12-24 |
| Branches, pull requests, reviews | Change control and review | Available on Free; required reviewers in private repositories need Pro | Pro: required PR reviewers and multiple reviewers in private repos | PR discussion lives on GitHub; the merged history stays in Git | Plans | 2026-12-24 |
| Branch protection, rulesets, CODEOWNERS | Enforced review and ownership rules | Not available in private repositories on Free; available in public repositories | Pro, Team, or Enterprise: protected branches, rulesets, code owners in private repos | Rules are platform settings, not files; CODEOWNERS file itself is portable | Plans; `catalog/platform-capabilities.yaml` | 2026-12-24 |
| GitHub Actions | Continuous validation and scheduled batch execution | Private repos: $12 USD included compute per month (pricing page lists 2,000 CI/CD minutes). Actions storage 500 MB (shared with Packages). Cache 10 GB per repository | Pro: $18 included compute, 1 GB Actions storage | Workflow YAML is GitHub-specific, but steps run ordinary scripts that run anywhere | Included usage; Actions billing; `catalog/platform-capabilities.yaml` | 2026-12-24 |
| Actions repository secrets | CI-only credential injection | Available for repository Actions secrets | n/a | Values are write-only in settings; names are pointers | `catalog/platform-capabilities.yaml` | 2026-12-24 |
| Environments and environment secrets | Deployment gates and scoped secrets | "Users with GitHub Free plans can only configure environments for public repositories." Environment secrets follow the same rule | Pro or Team: environments in private repos; required reviewers and wait timers stay public-repo only on Free, Pro, and Team | Environment settings are platform configuration | Manage environments | 2026-12-24 |
| GitHub Apps | Scoped machine access | Unlimited apps; fine-grained permissions, selected repositories, short-lived installation tokens | n/a | Standard app installation model | `catalog/platform-capabilities.yaml` | 2026-12-24 |
| GitHub MCP server | Model-agnostic AI agent access | "Available to all GitHub users regardless of plan type"; individual tools inherit the access requirements of the matching feature | Tools tied to paid features need that subscription | Open protocol (MCP) | GitHub MCP server | 2026-12-24 |
| Webhooks and `repository_dispatch` | Event notification and external triggering | Webhooks are a core repository feature. `repository_dispatch` is created through the GitHub API to trigger a workflow from activity outside GitHub. Plan-specific webhook limits were not checked: `unverified` | n/a | Standard HTTP callbacks and REST API | Events that trigger workflows; About webhooks | 2026-12-24 |
| Dependabot | Dependency vulnerability alerts and updates | Dependabot alerts and security and version updates are included on Free | n/a | Alerts are GitHub data; dependency manifests are portable | Plans; `catalog/platform-capabilities.yaml` | 2026-12-24 |
| Secret scanning | Detect committed credentials | Free for public repositories. Not listed for user-owned private repositories on Free or Pro | Organization private repos: Secret Protection on Team or Enterprise Cloud | n/a | Secret scanning docs; `catalog/platform-capabilities.yaml` | 2026-12-24 |
| Push protection | Block secrets before they are pushed | Repository push protection "Requires GitHub Secret Protection". Push protection for users "stops you from pushing secrets to public repositories on GitHub" | Available where Secret Protection applies | n/a | Push protection | 2026-12-24 |
| Code scanning (CodeQL) | Static code analysis | Available for public repositories; private repositories need a GitHub Code Security license | Code Security can be bought on Team or Enterprise | SARIF output is a standard format | Code scanning | 2026-12-24 |
| Issues and Projects | Task and work tracking | Included on Free | n/a | Export through API | `catalog/platform-capabilities.yaml` | 2026-12-24 |
| Wikis | Long-form documentation | "Available in public repositories with GitHub Free ... and in public and private repositories with GitHub Pro" and higher | Pro: wikis in private repos | Wiki is a separate Git repository | About wikis | 2026-12-24 |
| Discussions | Community forum | Can be enabled on public and private repositories; plan gating not checked: `unverified` | n/a | Forum content lives on GitHub | Discussions quickstart | 2026-12-24 |
| GitHub Pages | Static site hosting | Public repositories only on Free | Pro or Team: Pages from private repos; published site stays public unless Enterprise Cloud | Static HTML is portable | Plans | 2026-12-24 |
| GitHub Packages | Package registry | 500 MB storage (shared with Actions artifacts) and 1 GB data transfer per month | Pro: 2 GB storage, 10 GB transfer | Registry-specific | Included usage | 2026-12-24 |
| Releases | Versioned distribution | Up to 1,000 assets per release; each file under 2 GiB | n/a | Tags and release archives are standard Git artifacts | About releases | 2026-12-24 |
| Codespaces | Cloud development environment | Personal Free: 120 core hours and 15 GB-month storage per month | Pro: 180 core hours, 20 GB-month | Dev container configuration is portable | Included usage; `catalog/platform-capabilities.yaml` | 2026-12-24 |
| GitHub Copilot | AI coding assistance | Separate Copilot plans, including Copilot Free; not part of the GitHub Free repository plan | Paid Copilot plans | Assistant-specific | Copilot plans | 2026-12-24 |
| GitHub Models | Hosted model inference | Retired: "As of July 30, 2026, GitHub Models has been fully retired." The playground, model catalog, inference API, and BYOK are no longer available | Not available | n/a | GitHub changelog, 2026-07-30 | 2026-12-24 |

## Stage 2 — C4 Disposition

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| Repositories | `adopt` | Git | Sole authority for policies, frameworks, skills, schemas, catalogs, registries, knowledge, and registers | None on Free for storage |
| Branches, pull requests, reviews | `adopt` | Git (via GitHub PR workflow) | Every change goes through a branch and pull request; no direct pushes to `main` | Required reviewers are not enforceable in this private repo on Free |
| CODEOWNERS | `adopt` | Git (`.github/CODEOWNERS`) | Records ownership for review routing | Honor system on Free private repos: review by code owners is not enforced. Pro/Team upgrade trigger |
| GitHub Actions | `adopt` | GitHub Actions (execution engine; results are not a data store) | CI validation (`validate` and `validate-sql`) and scheduled light repository checks | Stay within $12 monthly included compute and 500 MB storage |
| GitHub Apps, OAuth, and MCP connectors | `adopt` / `bridge` | Vault holds credentials; Git holds content | Model-agnostic agent access to the repository through fine-grained apps and MCP; connectors only transport data | MCP tools inherit feature-level plan limits |
| Webhooks and `repository_dispatch` | `bridge` | Source system of the event | Event triggers to Cloudflare Workers or Power Automate; payloads are signals, not records | Plan-specific limits `unverified` |
| Actions repository secrets | `bridge` | Vault (master credentials) | CI-only copies of non-user secrets needed by workflows | Repository secrets only |
| Environments and environment secrets | `defer` | Vault | Not configurable in private repositories on Free | Needs Pro or Team for private repos |
| Dependabot alerts and updates | `adopt` | GitHub (security signal); fixes land through PRs | Included on Free; updates arrive as pull requests reviewed like any change | None found |
| Secret scanning | `reject` (reliance) | `scripts/validate.py` secret scan (Check #5) plus vault pointers | Not available for this user-owned private repository | Revisit only if the repository moves to an organization plan with Secret Protection |
| Push protection | `reject` (reliance) | Check #5 and review before merge | Repository push protection requires Secret Protection; user push protection covers public repositories | Same as secret scanning |
| Code scanning (CodeQL) | `defer` | None needed now | Private repositories need a Code Security license; the hub is mostly Markdown, YAML, and SQL | Revisit if substantial application code is added |
| Issues | `reject` | Linear (tasks); `registers/` and Neon (opportunities) | Would create a second task and opportunity tracker | n/a |
| Projects | `reject` | Linear | Board views over issues; same overlap as Issues | n/a |
| Wiki | `reject` | Git (`knowledge/` and Markdown docs) | Not available in private repos on Free, and would split documentation from versioned files | Pro would unlock it, still rejected for the dual-store reason |
| Discussions | `reject` | Linear (work discussion) and PR reviews (change discussion) | No need for a forum; keeps conversation next to the work | n/a |
| GitHub Pages | `reject` | Cloudflare Pages (dashboards) | Public repositories only on Free; private content must not be published | See `catalog/platform-integrations.yaml` `github-to-cloudflare-dashboard` |
| Packages | `defer` | None needed now | No packages are published; storage is shared with Actions artifacts | Revisit if a reusable package is produced |
| Releases | `defer` | Git tags | No distribution need yet; tags can mark versions | n/a |
| Codespaces | `defer` | Local or agent development environments | Optional browser development within the free quota; not a system of record | 120 core hours and 15 GB-month per month |
| GitHub Copilot | `defer` | Any assistant is an interchangeable client | Assistants must stay model-agnostic; Copilot may be used as one client but is never required | Separate Copilot plan |
| GitHub Models | `reject` | None | Retired on 2026-07-30 | n/a |

### Disposition summary

- **Adopt:** Repositories; branches, pull requests, reviews; CODEOWNERS (honor system on Free private repos); GitHub Actions; GitHub Apps and MCP access (also a bridge); Dependabot.
- **Bridge:** Webhooks and `repository_dispatch`; Actions repository secrets; GitHub Apps, OAuth, and MCP connectors as transports.
- **Defer:** Environments and environment secrets; CodeQL; Packages; Releases; Codespaces; Copilot.
- **Reject:** Issues; Projects; Wiki; Discussions; Pages; reliance on secret scanning and push protection; GitHub Models (retired).

### How Check #5 complements GitHub security

Because secret scanning and repository push protection are not available for this user-owned private repository, the repository relies on Check #5, "Scan for accidental secrets" in `scripts/validate.py`, which runs locally and in CI on every push and pull request. It detects patterns after a commit reaches a branch; it does not block the push itself. If a secret is found, follow `policies/security-approvals.md`: stop, do not repeat it, tell the owner, and rotate the credential. Dependabot remains adopted for dependency alerts, which Check #5 does not cover.

## Stage 3 — EIP Integration Contracts

| Feature | Mechanism | Direction | Data classes & highest confidentiality tier | Auth / credential pointer | Rate / quota limits | Failure / retry fallback |
|---|---|---|---|---|---|---|
| Repositories, branches, PRs, reviews, CODEOWNERS | `cli` (Git) and `mcp` or `rest_graphql_api` for agents | `bidirectional` | Policies, frameworks, registries, registers, state; up to `Internal`. Never `Confidential-NDA` or `Restricted` bodies, never raw secrets | Owner session or GitHub App installation token; pointer in the vault, never in Git | Unlimited repositories; storage guidance in GitHub docs | If a push or PR fails, keep work on the branch and retry; owner reviews before merge |
| GitHub Actions (CI and scheduled checks) | `scheduled_batch` and event-triggered workflows | `inbound` (reads the repository) | Repository content up to `Internal`; CI logs must not print secrets | Built-in workflow token `GITHUB_TOKEN` with least permissions | $12 included compute per month for private repos; 500 MB Actions storage; 10 GB cache per repo | Failed CI blocks merge by policy; fix on the branch. If quota is exhausted, run `scripts/validate.py` locally |
| GitHub Apps, OAuth, MCP connectors | `mcp` and `oauth_app` | `bidirectional` | Repository metadata and `Internal` content; no confidential bodies | App installation token or connector authorization held outside Git | MCP available on all plans; tools inherit feature limits | Fall back to Git CLI or the owner; never widen token scope to work around a failure |
| Webhooks and `repository_dispatch` | `webhook_event` | `bidirectional` (outbound webhooks; inbound dispatch) | Event metadata and IDs; no confidential bodies or secrets in payloads | Webhook secret or API token stored in the vault or receiver secret store | `unverified` | Receiver retries or the scheduled batch catches missed events; log failures as telemetry |
| Actions repository secrets | `cli` / settings (injected at workflow runtime) | `inbound` (to workflows) | CI-only non-user secrets; master copies stay in the vault | Pointer names such as `env:DB_PRIMARY_URL`; values never committed | n/a | If a secret is missing, the workflow fails closed and reports; owner restores it from the vault |
| Dependabot | `scheduled_batch` (platform-run) | `inbound` (opens PRs) | Dependency manifests and alerts; `Internal` | Platform-managed | Included on Free | Review Dependabot PRs like any PR; close if not applicable |

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability / low lock-in 25%, Security & tenant isolation 20%, AI/MCP & API interoperability 15%, Operational simplicity 15%. Scores are 0 to 5 judgement calls based on Stage 1 facts and the catalogs. They are proposals for owner review, not approved decisions.

### Capability: repository CI validation and scheduled light checks

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| GitHub Actions | 4 | 3 | 4 | 4 | 5 | 3.90 |
| Power Automate | 3 | 2 | 4 | 3 | 2 | 2.80 |
| Cloudflare Workers | 4 | 3 | 4 | 4 | 3 | 3.60 |

GitHub Actions 4×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 5×0.15 = 3.90. Power Automate 3×0.25 + 2×0.25 + 4×0.20 + 3×0.15 + 2×0.15 = 2.80. Cloudflare Workers 4×0.25 + 3×0.25 + 4×0.20 + 4×0.15 + 3×0.15 = 3.60.

Outcome: GitHub Actions runs repository CI and scheduled repository checks. Cloudflare Workers stays the choice for webhook receivers and external monitors; Power Automate stays the choice for Microsoft 365 flows. No overlap remains because each engine owns a different trigger domain.

### Capability: operational task tracking

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| GitHub Issues | 5 | 3 | 3 | 4 | 3 | 3.65 |
| Linear | 4 | 3 | 4 | 5 | 4 | 3.90 |

GitHub Issues 5×0.25 + 3×0.25 + 3×0.20 + 4×0.15 + 3×0.15 = 3.65. Linear 4×0.25 + 3×0.25 + 4×0.20 + 5×0.15 + 4×0.15 = 3.90.

Outcome: Linear owns operational tasks; GitHub Issues and Projects are rejected for tasks. Opportunities stay in `registers/` and later Neon.

### Capability: authoritative storage of hub knowledge and records

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| GitHub repository | 5 | 5 | 4 | 4 | 5 | 4.65 |
| Neon | 4 | 4 | 5 | 4 | 3 | 4.05 |
| SharePoint | 4 | 2 | 4 | 3 | 3 | 3.20 |

GitHub 5×0.25 + 5×0.25 + 4×0.20 + 4×0.15 + 5×0.15 = 4.65. Neon 4×0.25 + 4×0.25 + 5×0.20 + 4×0.15 + 3×0.15 = 4.05. SharePoint 4×0.25 + 2×0.25 + 4×0.20 + 3×0.15 + 3×0.15 = 3.20.

Outcome: this is not a winner-takes-all choice. The score compares fitness for versioned, human-readable hub files. `catalog/storage-routing.yaml` already splits authority: Git for policies, registries, and registers; Neon for the intelligence-notes corpus, temporal events, indicators, and telemetry; SharePoint/Microsoft 365 for raw emails, documents, and confidential bodies. Each keeps its class.

### Capability: credential storage

| Candidate | Headroom (25%) | Portability (25%) | Security (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| GitHub Actions secrets | 5 | 2 | 3 | 2 | 4 | 3.25 |
| Vault (master credential store) | 4 | 4 | 5 | 3 | 3 | 3.90 |

GitHub secrets 5×0.25 + 2×0.25 + 3×0.20 + 2×0.15 + 4×0.15 = 3.25. Vault 4×0.25 + 4×0.25 + 5×0.20 + 3×0.15 + 3×0.15 = 3.90.

Outcome: the vault is the master store for credentials. GitHub Actions secrets hold only CI-only copies needed at workflow runtime, referenced by pointer names in the repository.

### Decision records and catalog updates

- These outcomes confirm existing catalog positions (`catalog/storage-routing.yaml`, `catalog/platform-integrations.yaml`). No new `DEC-*` record is required unless the owner wants to formalise them; any such record would be created as `state: proposed` for owner approval.
- `catalog/platform-capabilities.yaml`: refined the GitHub entry with Actions storage of 500 MB on Free and 1 GB on Pro, the private-repository limits for environments, wikis, CodeQL, and push protection, MCP availability on all plans, and the GitHub Models retirement.
- `catalog/platform-integrations.yaml` and `catalog/capabilities.yaml`: no change needed; existing entries agree with these dispositions.

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| A direct push to `main` or a merge without owner review happens despite the policy workflow | Git history or PR log | Propose GitHub Pro for enforced branch protection and CODEOWNERS review on this private repository |
| Enforced deployment gates or environment secrets are needed | A workflow needs approvals or scoped secrets | Consider Pro for environments in private repos; required reviewers still need Enterprise for private repos on Pro/Team |
| Actions usage regularly uses up the $12 monthly included compute, or storage approaches 500 MB | Billing usage emails at 90% and 100% | Shorten workflows, delete artifacts, or evaluate Pro |
| Secret scanning alerts become necessary for this private repository | Repeated secret findings that Check #5 caught late | Evaluate moving to an organization plan with Secret Protection |
| Codespaces usage regularly reaches 120 core hours or 15 GB-month | Codespaces usage page | Stop idle codespaces or evaluate Pro |

## Next Platform Assessment Queue

1. Microsoft 365
2. Neon
3. Cloudflare
4. Linear
5. HubSpot
6. Vercel / Replit

## Next review

- Review on 2027-03-24, or earlier if GitHub changes plan limits, the repository moves to an organization, or an upgrade trigger fires.
