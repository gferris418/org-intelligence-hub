---
name: verify-and-calibrate
description: Run pre-merge or periodic quality and calibration checks. Use before merging changes, on a schedule, at the quarterly or ad-hoc learning review, or when forecasts are resolved. Runs scripts/validate.py, checks output guardrails, scores resolved FCST-* forecasts, computes classification, cascade, and calibration metrics, and prepares shadow-tested recalibration proposals for the learning loop. Domain-neutral. Policy or weight changes ship only as owner-approved pull requests logged as DEC-* (policy_change).
metadata:
  version: "0.2"
  lifecycle_stage: verify
  type: skill
---

# Skill: Verify and Calibrate

Version: 0.2 · Type: skill (uses the deterministic validator script) · Lifecycle stage: verify (see `skills/README.md`) · Owner approval required at marked gates.

Checks that repository content and agent outputs meet the rules, and turns forecast outcomes into evidence-based, owner-approved improvements.

## Before you start

Read, in order: `state/current.md`, `policies/security-approvals.md`, `policies/agent-operations.md` (sections 3 and 10), `policies/information-science.md` (sections 13 and 15), `evals/README.md`, `policies/forecasting-and-calibration.md`, `policies/learning-loop.md`, `telemetry/schema.json`, `templates/forecast.md`, and `templates/decision.md`.

## Steps

### 1. Run the repository validator

- Run `uv run --with pyyaml --with jsonschema python3 scripts/validate.py` (in CI: `python scripts/validate.py`).
- Record every failed check and warning. Do not merge while a check fails.

### 2. Check output guardrails

For the records or outputs under review, check:
- Canonical IDs exist and match their formats; no silent duplicates.
- `sector`, `domain`, and `industry` tags are canonical taxonomy slugs; relations use approved predicates from `registry/relations.yaml`.
- Provenance tiers and sources are present; `rights_status` and `confidentiality_tier` are set appropriately.
- No raw secrets (passwords, tokens, API keys, connection strings).
- Cross-company isolation is respected.

### 3. Score resolved forecasts

- For each resolved `FCST-*`, check `actual_numeric` / `actual_label`, `resolved_at`, `error_metric_name` (for example `brier_score` or `mae`), and `error_value`.
- Check `factor_attribution` separates external factor shock from weight/model error.

### 4. Compute metrics

- Compute `classification_metrics`, `cascade_metrics`, and `calibration_metrics` as defined in `telemetry/schema.json`, and record them in telemetry for the run.
- Compare with evaluation targets in `evals/README.md`, including tender/opportunity intake recall `>= 0.95`.

### 4a. Review commercial performance and post-award outcomes

- Review telemetry `commercial_performance`: hypotheses created and converted to solicitation, bids submitted, awards won and lost, win rate, pipeline and realized value, and median cycle days to award.
- Review post-award records (`AWD-*`) for all tracked opportunities, won, lost, or no-bid, and upcoming renewals (`v_upcoming_renewals`) that may become upstream signals.
- Include these as inputs to the quarterly or ad-hoc learning loop (`policies/learning-loop.md`).

### 4b. Weekly Gemba Walk on real outputs

- Once a week, sample real outputs (answers, notes, scores), **including ones that looked correct**.
- Read each output side by side against its sources.
- Ask "why" for every gap until you reach a fixable root cause (a glossary term, a skill step, or a policy).
- Turn each finding into a permanent replay case (`evals/cases/`) and record the root cause. See `policies/learning-loop.md`.

### 5. Prepare recalibration proposals

- From errors and attribution, draft weight or threshold adjustments.
- Shadow-test each proposal on historical bitemporal snapshots ("what we knew on date X") against the current live settings.
- Reject any proposal that lowers tender recall below `>= 0.95`.
- Separate single-loop proposals (weights, thresholds, Stage-0 rules, subscriptions) from double-loop proposals (rubric criteria, taxonomy structure, focus domains, strategic priorities).

### 6. Governance (approval gate)

- Present findings and proposals to the owner. Never change live weights, thresholds, or policies directly.
- Every policy or weight change ships as an **owner-approved pull request** and is logged as a `DEC-*` with `decision_type: policy_change`.

## Output

- Validator result and list of failures and warnings.
- Guardrail findings per record or output.
- Forecast error summary and metrics (`classification_metrics`, `cascade_metrics`, `calibration_metrics`).
- Shadow-tested recalibration proposals with backtest results and recall-guard checks.
- Draft `DEC-*` (`policy_change`, `state: proposed`) for proposals the owner may approve.

## Stop conditions

- Stop and report if validation fails; do not proceed to merge.
- Stop and escalate if a raw secret is found; do not repeat it.
- Stop before promoting any change the owner has not approved.
