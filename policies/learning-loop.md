# Policy: Learning Loop

How the hub learns from outcomes and improves its rules. Domain-neutral: applies to every operating company, country, sector, and domain.

## 1. Cadence

- **Quarterly review** of outcomes, evaluations, and classification health.
- **Ad-hoc review** after a major tender win or loss, or when `unclassified` items or `proposed_new_terms` spike repeatedly, or when forecast calibration drifts (see `policies/forecasting-and-calibration.md`).

## 2. Inputs

- Lessons-learned records (`templates/lessons-learned.md`, `LL-*`).
- Decision Register outcomes (`registers/decisions/`, `DEC-*`), including bid/no-bid results and win/loss outcomes.
- Evaluation results and replay cases (`evals/`).
- Telemetry `classification_metrics` and `cascade_metrics` (`telemetry/schema.json`).
- Forecast calibration metrics (`policies/forecasting-and-calibration.md`): Brier score, MAE, and factor-drift attribution (external factor shock vs. weight/model error) from resolved `FCST-*` forecasts, summarized in telemetry `calibration_metrics`.
- Commercial-performance metrics (telemetry `commercial_performance`: hypotheses created and converted to solicitation, bids submitted, awards won and lost, win rate, pipeline and realized value, median cycle days to award).
- Post-award outcomes for all tracked opportunities (`AWD-*` records; `opportunity_awards`, `v_upcoming_renewals`), including winners, awarded values, and renewal windows.

## 3. Single-loop learning (improve within current rules)

Tune how existing rules are applied:
- scoring weights in `policies/scoring-rubric.md`;
- review thresholds for `classification_confidence` and `needs_review`;
- Stage-0 filter rules (`policies/agent-operations.md`, section 10);
- subscription sources in `catalog/subscriptions.yaml`;
- shadow-tested recalibration proposals for forecasting weights and thresholds (`policies/forecasting-and-calibration.md`, section 3), backtested on bitemporal snapshots and checked against the `>= 0.95` tender-recall guard.

## 4. Double-loop learning (question the rules themselves)

Question whether the current rules and assumptions are right:
- scoring rubric criteria;
- taxonomy structure (`registry/taxonomy.yaml`);
- focus domains and domain packs;
- the CEO advisor's strategic priorities (`personas/ceo-advisor.md`);
- forecasting rubric or model redesign when calibration errors persist and `factor_attribution` shows weight/model error that tuning cannot fix.

## 5. Governance

- Agents prepare the review and propose changes; they do not apply them on their own.
- Every resulting change ships as an **owner-approved pull request**.
- Every resulting change is logged as a decision in `registers/decisions/` with `decision_type: policy_change` (`templates/decision.md`), including the evidence and the review it came from.
