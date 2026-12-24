---
forecast_id: FCST-<YEAR>-<NNNN>   # e.g. FCST-2026-0001
title: ""
subject_type: null            # opportunity | demand | price | lead_time | budget | macro_indicator | custom
subject_id: null              # canonical ID or stable key of what is forecast
scale_level: null             # macro | meso | micro
prediction_type: null         # probability | point_and_interval | categorical | date_window
made_at: YYYY-MM-DDTHH:MM:SSZ # when the prediction was made (recorded time)
horizon_days: null            # forecast horizon in days
target_date: null             # YYYY-MM-DD the prediction is about (horizon_days and/or target_date)
predicted_probability: null   # 0..1, for prediction_type probability
predicted_value: null         # point estimate, for point_and_interval
lower_bound: null             # interval lower bound
upper_bound: null             # interval upper bound
predicted_label: null         # for categorical
predicted_date_from: null     # for date_window
predicted_date_to: null       # for date_window
unit: null                    # unit of the predicted quantity, e.g. days, units, index
currency: null                # ISO 4217 code, e.g. USD, BDT; null when not money
confidence_level: null        # 0..1
factor_snapshot: []           # [{indicator_obs_id, indicator_id, scale_level, value, weight, recorded_at}]
model_version: null
status: open                  # open | resolved | voided
# Resolution (fill when the outcome is known; never rewrite the prediction above)
actual_numeric: null
actual_label: null
resolved_at: null
error_metric_name: null       # brier_score | mae | mape | log_loss | days_error | exact_match
error_value: null
factor_attribution: null      # {external_factor_shock: ..., weight_model_error: ..., notes: ...}
# Dimensions
own_company_id: null          # OWN-<COUNTRY>-<SLUG>
country_code: null            # ISO 3166-1 alpha-2
sector: null
domain: null
industry: null
confidentiality_tier: Internal   # Public | Internal | Confidential-NDA | Restricted
retention_class: null         # permanent | project_plus_5y | tender_plus_2y | ephemeral_90d
version: 1
steward: null
source_of_record: null
verified_at: null
---

# <Title> — Forecast

## Question and horizon

_What is being predicted, for which subject (`subject_id`), at which `scale_level`, and by when (`horizon_days` / `target_date`)._

## Prediction

_The predicted value, bounds, or label, with `confidence_level`, unit, and currency. State assumptions._

## Factor snapshot

_The exact inputs used at prediction time. Record the observation IDs as known then (bitemporal: no later revisions)._

| Observation ID | Indicator | Scale | Value | Weight | Recorded at |
|---|---|---|---|---|---|

## Resolution

_Actual outcome (`actual_numeric` / `actual_label`) and `resolved_at`. Leave empty while `status: open`._

## Error score

_Metric (`error_metric_name`) and `error_value`, computed after resolution._

## Factor attribution

_Separate **external factor shock** (inputs moved in ways not knowable at prediction time) from **weight/model error** (known inputs were weighted or combined poorly). Only weight/model error supports a recalibration proposal (`policies/forecasting-and-calibration.md`, section 3)._

| Cause | Contribution | Evidence |
|---|---|---|
| External factor shock | | |
| Weight/model error | | |
