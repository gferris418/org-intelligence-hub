---
id: DEC-YYYY-NNN
decision_type: bid | no_bid | pursue | drop | supplier_select | commitment | approval | exception | policy_change | standard | policy | other
exception_reason: null   # required in practice when decision_type is exception: why the rule was departed from, and who approved it
# ABOUT an object
target_type: own_company | buyer | supplier | product | opportunity | project | policy | subscription | other
target_id: null
# Dimensions
own_company_id: null   # OWN-<COUNTRY>-<SLUG>
country_code: null     # ISO 3166-1 alpha-2
sector: null
domain: null
industry: null
# BINDS an owner
owner: null
authority_limit: null
recommended_by: null   # assistant/persona, if any
# State and SUPERSEDES
state: proposed        # proposed | active | superseded
supersedes_decision_id: null
# Evidence and expiry
evidence: []           # [{evidence_id: stable-key, source: "", provenance_tier: verified | reported | inferred}]
decided_on: null       # YYYY-MM-DD, set when state becomes active
review_date: null
expires_at: null
outcome: pending       # pending | won | lost | not_applicable
related_ids: []
retention_class: null      # permanent | project_plus_5y | tender_plus_2y | ephemeral_90d
confidentiality_tier: Internal   # Public | Internal | Confidential-NDA | Restricted
---

# <Decision title>

## Decision

_What was decided, in one or two sentences._

## About

- Target: `<target_type>` `<target_id>`
- Own company: `<own_company_id>`

## Owner and authority

- Owner:
- Authority limit:
- Approved by (when moved to active):

## Options considered

## Rationale

## Assumptions (and how each could be checked)

## Evidence

| Source | Provenance tier | Notes |
|---|---|---|
| | verified / reported / inferred | |

## Supersedes

_Older decision replaced by this one (`supersedes_decision_id`), if any. The older decision's `state` becomes `superseded`._

## Review / expiry

- Review date:
- Expires at:

## Outcome

_Fill in when known._

## Approval packet (for approval requests)

| Item | Content |
|---|---|
| Proposed action | |
| Impact | |
| Top 3 evidence items | 1. (provenance tier) · 2. (provenance tier) · 3. (provenance tier) |
| Policy checks passed | |
| Target record version / updated_at at request | |
| Re-checked unchanged before execution | yes / no / not delayed |
