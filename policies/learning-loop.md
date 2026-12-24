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

## 6. Weekly Gemba Walk on real outputs

- Once a week, sample real outputs (answers, intelligence notes, scores), **including ones that looked correct**.
- Read each sampled output side by side against its sources.
- Ask "why" for each gap until the cause is fixable: a glossary or taxonomy term, a skill step, or a policy.
- Turn each finding into a permanent replay case in `evals/cases/`, and feed proposed fixes into the governance in section 5.

## 7. Consumers and the metric tree

**Key consumers of the hub and the questions they ask:**

| Consumer | Questions |
|---|---|
| Business owner | Which opportunities are worth pursuing? Where does the pipeline stall? Are forecasts calibrated? |
| Pursuit and delivery staff | What is due next, and what is blocked? Which supplier quotes or documents are missing? |
| AI assistants and personas | Which records are active, and what evidence supports them? Which slice is weak? |
| Reviewers and approvers | What is waiting for approval, and did the target change since it was proposed? |

**Metric tree for `commercial_performance`** (telemetry `telemetry/schema.json`):

| Level | Metric | Answers |
|---|---|---|
| North star | `realized_value` (and `win_rate`) | Are we winning valuable work? |
| Functional | `pipeline_value`, `bids_submitted`, `awards_won`, `awards_lost` | Is the pipeline healthy and converting? |
| Granular | `hypotheses_created`, `hypotheses_converted_to_solicitation`, `median_cycle_days_to_award` | Which stage stalls, and how long does the cycle take? |

Report metrics per dimension slice (`own_company_id`, `country_code`, `domain`) where data allows, so totals do not hide weak slices.
