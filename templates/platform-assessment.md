---
platform_id: PLAT-<NAME>          # ID in catalog/platform-capabilities.yaml
platform_name: <Platform name>
current_plan: <Plan and account or tenant type>
assessed_at: YYYY-MM-DD
next_review_at: YYYY-MM-DD
status: draft                     # draft | complete | superseded
sources: []                       # official URLs used, each with the date verified
---

# Platform Assessment: <Platform name>

Method: `frameworks/platform-assessment.md`. Template: `templates/platform-assessment.md`.

## Baseline

- Account / tenant:
- Current plan:
- Scope of use in this ecosystem:
- Assessment date and assessor:

## Stage 1 — Feature & Tier Matrix

| Feature / sub-product | Neutral capability need | Current tier: verified limit | Next paid tier: what changes | Lock-in / portability notes | Source URL | Verified |
|---|---|---|---|---|---|---|
| | | | | | | YYYY-MM-DD |

## Stage 2 — C4 Disposition

Dispositions: `adopt` (primary owner), `bridge` (connector or trigger only), `defer` (revisit later), `reject` (another tool owns it).

| Feature / sub-product | Disposition | Owning system of record | Rationale | Tier caveat |
|---|---|---|---|---|
| | | | | |

## Stage 3 — EIP Integration Contracts

Required for every `adopt` or `bridge` feature.

| Feature | Mechanism | Direction | Data classes & highest confidentiality tier | Auth / credential pointer | Rate / quota limits | Failure / retry fallback |
|---|---|---|---|---|---|---|
| | `mcp` / `rest_graphql_api` / `webhook_event` / `scheduled_batch` / `file_sync` / `cli` / `oauth_app` | `inbound` / `outbound` / `bidirectional` | | pointer only, never a raw secret | | |

## Stage 4 — Overlap & Trade-off Scorecard

Weights: Free-tier headroom 25%, Portability / low lock-in 25%, Security & tenant isolation 20%, AI/MCP & API interoperability 15%, Operational simplicity 15%. Scores 0 to 5.

### Capability: <capability in dispute>

| Candidate | Free-tier headroom (25%) | Portability (25%) | Security & isolation (20%) | AI/MCP & API (15%) | Simplicity (15%) | Weighted total |
|---|---|---|---|---|---|---|
| | | | | | | |

- Outcome:
- Decision record: `registers/decisions/DEC-YYYY-NNN.md` (proposed until the owner approves)
- Catalog updates:

## Upgrade / Migration Triggers

| Trigger | Evidence to watch | Action |
|---|---|---|
| | | |

## Next review

- Review date:
- Reasons to review earlier:
