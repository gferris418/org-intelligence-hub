# Framework: Analytical Methods

version: 1.0

Portable, domain-neutral methods for commercial and organizational intelligence across public, private, and institutional markets.

## 1. Opportunity hypothesis tree

Track opportunities before formal solicitation (`policies/intake-workflow.md`, upstream stages):

```
signal -> hypothesis -> pre_solicitation -> intake (formal solicitation) -> ...
```

| Stage | Meaning | Record |
|---|---|---|
| `signal` | Early indication: need, programme, project, budget line, approval, renewal window | `upstream_signal_type`, `programme_ref`, source |
| `hypothesis` | Reasoned expectation that an opportunity will materialize | `hypothesis_rationale` + `hypothesis_provenance_tier` |
| `pre_solicitation` | Known upcoming solicitation, e.g. after an RFI or market sounding | `expected_solicitation_date` |

- Branch the tree by buyer, programme, and lot; keep alternatives explicit.
- Upcoming renewals (`v_upcoming_renewals`) are candidate signals.
- Count conversions from hypothesis to solicitation (telemetry `commercial_performance`).

## 2. Competitor / incumbent matrix

| Org ID (canonical) | Incumbent? | Expected role | Estimated strength | Evidence | Provenance tier |
|---|---|---|---|---|---|

- Use existing canonical organization IDs; never create duplicate organization records.
- Record competitors on the opportunity (`competitor_ids`, Competitors section) and competition with `competes_with`.
- An organization can be a partner on one bid and a competitor on another; assess per opportunity.

## 3. Partnerability scorecard

For OEMs, suppliers, solution providers, contractors, distributors, system integrators, JV partners, and local agents (`policies/master-entity-registry.md`, section 7):

| Factor | Values |
|---|---|
| `partner_types` | `oem`, `supplier`, `solution_provider`, `contractor`, `distributor`, `system_integrator`, `jv_partner`, `local_agent` |
| `exclusivity_status` | `none`, `non_exclusive`, `exclusive_territory`, `exclusive_opportunity`, `unknown` |
| `local_representation` | `direct`, `authorized_local_agent`, `needs_local_partner`, `unknown` |
| `compliance_status` | `cleared`, `pending_review`, `restricted`, `unknown` |
| `responsiveness` | `high`, `medium`, `low`, `unknown` |
| `co_bid_history_note` | Free text with sources |

These are nominal or ordinal labels; do not average them. Unknown is not a negative value.

## 4. Stakeholder influence map

- People are `PER-*`; roles are time-bounded `ROLE-*` assignments with `influence_type`: `formal_approver`, `committee_voter`, `technical_recommender`, `informal_influencer`, `gatekeeper`.
- Map organization structure with `parent_org_id` and `unit_type`.
- Show who approves, who recommends, who influences, and the evidence for each link, with provenance tiers.

## 5. Forecast factor-drift attribution

When a forecast (`FCST-*`) is resolved (`policies/forecasting-and-calibration.md`):

1. Compute the error with the metric for the prediction type (`brier_score`, `mae`, `mape`, `log_loss`, `days_error`, `exact_match`). Helper: `scripts/score_forecast.py`.
2. Compare each factor in `factor_snapshot` with its value at resolution.
3. Attribute error to:
   - **external factor shock**: inputs moved in ways not knowable at prediction time;
   - **weight/model error**: known inputs were weighted or combined poorly.
4. Only weight/model error supports changing weights, and only through shadow-tested, owner-approved changes.
