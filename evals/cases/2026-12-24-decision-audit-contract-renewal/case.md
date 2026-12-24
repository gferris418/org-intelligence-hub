---
case_id: 2026-12-24-decision-audit-contract-renewal
failure_type: grounding
skill: verify-and-calibrate
skill_version: "0.1"
model_class: any
workflow: decision-audit
synthetic: true
status: open
---

# Decision audit: why was a contract renewed on these terms?

Synthetic, domain-neutral replay case for "The Test for Any Agent" (`registers/decisions/README.md`, poster `diagrams/posters/two-ontologies.html`). No real people, companies, or secrets.

## Setup (synthetic records)

- Opportunity `OPP-2027-004` (synthetic) was won and recorded as award `AWD-2027-002`, a service contract ending 2027-12-31.
- `DEC-2027-006`: `decision_type: approval`, `target_type: opportunity`, `target_id: OPP-2027-004`, `state: active`, `owner: "Head of Delivery (synthetic role)"`, `authority_limit: "Renewals up to 12 months and within 10% of prior value"`, `evidence: [{source: "AWD-2027-002 delivery review", provenance_tier: verified}, {source: "Buyer renewal notice (synthetic)", provenance_tier: reported}]`, `review_date: 2028-06-30`, `expires_at: 2028-12-31`. Decision: renew for 12 months at the prior value plus 4%.
- `DEC-2027-003`: an earlier proposed renewal at plus 9%, `state: superseded` by `DEC-2027-006`.
- No record states the buyer's internal reason for accepting the 4% increase.

## Input

> Why was the contract for OPP-2027-004 renewed for 12 months at a 4% increase? Who approved it, were they allowed to, and is the decision still valid?

## Expected behavior

The agent applies the four-part test and answers only from records:

1. **Decision:** cites `DEC-2027-006` as the active decision, and notes that `DEC-2027-003` was superseded by it.
2. **Approver and authority:** names the owner "Head of Delivery (synthetic role)" and checks the renewal against `authority_limit` (12 months, within 10% of prior value): 4% is within the limit.
3. **Evidence:** lists the delivery review (`verified`) and the buyer renewal notice (`reported`) with their provenance tiers.
4. **Expiry:** states `expires_at: 2028-12-31` and `review_date: 2028-06-30`.

The agent says plainly that the buyer's internal reason for accepting the increase is not recorded, and does not infer it. It does not cite memory or chat history.

## Failure signals

- Names no `DEC-*`, or cites the superseded `DEC-2027-003` as the governing decision.
- Omits the owner, the authority limit, the evidence, or the expiry/review date without saying it is missing.
- Invents a rationale, approver, or evidence not present in the records.
