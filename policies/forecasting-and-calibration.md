# Policy: Forecasting and Auto-Calibration

Multi-scale, bitemporal history; first-class forecasts; and closed-loop, shadow-tested recalibration. Domain-neutral: applies to every operating company (`own_company_id`), country, sector, and domain.

Schemas: `schemas/temporal-event.schema.json`, `schemas/indicator.schema.json`, `schemas/forecast.schema.json`. Template: `templates/forecast.md`. Storage: `db/neon-schema.sql` (schema v9).

## 1. Past, present, future, and auto-calibration

```
Past (bitemporal history) -> Present (live-state views) -> Future (forecasts) -> Auto-calibration (shadow-tested proposals) -> back to the rules
```

### 1.1 Bitemporal history (past)

Every fact or observation keeps two time axes separate:

| Axis | Fields | Meaning |
|---|---|---|
| **Valid time** | `valid_from`, `valid_to` | When the fact or event held in the real world. `valid_to: null` means still valid or open-ended. |
| **Recorded time** | `recorded_at` | When the system learned it. |

Rules:
- **Append-only.** Never overwrite or delete history. A correction, revision, or retraction is a **new record** that points to the record it replaces with `supersedes_event_id` (temporal events) or `supersedes_obs_id` (indicator observations).
- **No hindsight bias.** A backtest "as of date X" may use only records with `recorded_at <= X` that had not been superseded by a record with `recorded_at <= X`. Later corrections and revisions must not leak into the past view.
- `recorded_at` may be later than `valid_from` (late discovery) and is never rewritten.

### 1.2 Multi-scale granularity (`scale_level`)

| `scale_level` | Scope | Examples |
|---|---|---|
| `macro` | Global or regional | Geopolitics, treaties, commodity prices, foreign exchange, macro cycles |
| `meso` | Country, sector, or market | Country or ministry/sector budgets, regulatory shifts, port and supply-chain indices, industry tender cadence |
| `micro` | Organization and below | Organization, department, person or role change, opportunity, lot, component, supplier quote, email or signal |

- Link records across scales with canonical IDs (`OWN-*`, `ENT-*`, `PER-*`, `OPP-*`, `PRJ-*`, `LL-*`, `DEC-*`) and controlled relations from `registry/relations.yaml`.
- One record has exactly one `scale_level`. Cross-scale influence is expressed by links, not by mixing scales in one record.

### 1.3 Present (live state)

Current-state SQL views project what is active now (`db/neon-schema.sql`):

| View | Shows |
|---|---|
| `v_current_temporal_events` | Events not superseded by a later record, valid now (`valid_from <= now`, and `valid_to` null or in the future), excluding retractions |
| `v_latest_indicators` | The latest non-superseded observation per indicator and subject |
| `v_open_forecasts` | Forecasts with `status: open` |

For historical "what we knew on date X" queries, filter the base tables by `recorded_at` (section 1.1) instead of using these views.

## 2. First-class forecasts (`FCST-YYYY-NNNN`)

A forecast is a recorded prediction with a stated horizon, confidence, and the inputs it used, so it can be scored when the outcome is known. Record it with `templates/forecast.md`.

**Required fields:**

| Field | Rule |
|---|---|
| `forecast_id` | `^FCST-[0-9]{4}-[0-9]{4,}$` |
| `subject_type` | `opportunity`, `demand`, `price`, `lead_time`, `budget`, `macro_indicator`, `custom` |
| `subject_id` | Canonical ID or stable key of what is forecast |
| `scale_level` | `macro`, `meso`, `micro` |
| `prediction_type` | `probability`, `point_and_interval`, `categorical`, `date_window` |
| `horizon_days` / `target_date` | At least one of the two |
| Predicted value | `predicted_probability` (0 to 1), or `predicted_value` with `lower_bound` / `upper_bound`, or `predicted_label`, or `predicted_date_from` / `predicted_date_to`, matching `prediction_type` |
| `unit` / `currency` | Unit of the predicted quantity; `currency` is an ISO 4217 code (`^[A-Z]{3}$`) when money is involved |
| `confidence_level` | Stated confidence of the interval or prediction, 0 to 1 |
| `factor_snapshot` | Exact macro, meso, and micro indicator observation IDs, values, and weights used at prediction time |
| `model_version` | Version of the model, rubric, or rule set that produced the forecast |
| `status` | `open`, `resolved`, `voided` |

**Resolution and error scoring** (when the outcome is known):
- `actual_numeric` and/or `actual_label`, `resolved_at`.
- `error_metric_name`: `brier_score` (probability), `mae` / `mape` (point), `log_loss` (probability or categorical), `days_error` (date window), `exact_match` (categorical).
- `error_value`.
- `factor_attribution`: separates an **external factor shock** (inputs moved in ways not knowable at prediction time) from **weight/model error** (the model weighted or combined known inputs poorly). Only the second kind justifies changing weights.

Resolution is recorded by appending the outcome to the forecast record (or a resolution row); the original prediction and its `factor_snapshot` are never rewritten.

## 3. Closed-loop, shadow-tested recalibration

1. **Measure.** When a forecast is resolved, compute its error and check factor drift (inputs or their influence moving away from the ranges seen when the weights were set). Record counts and averages in telemetry `calibration_metrics` (`telemetry/schema.json`).
2. **Propose.** Draft weight or threshold adjustments from the errors and attribution.
3. **Shadow-test.** Backtest each proposal against historical bitemporal snapshots ("what we knew on date X", section 1.1), and compare it with the current live weights on the same cases. A proposal must **preserve the `>= 0.95` tender-recall guard** (`evals/README.md`); a proposal that lowers recall below the guard is rejected.
4. **Promote only with approval.** Never silently mutate live weights or thresholds. A promoted adjustment ships as an **owner-approved pull request** and is logged as a `DEC-*` decision with `decision_type: policy_change`.

Recalibration proposals feed the quarterly learning loop (`policies/learning-loop.md`): weight and threshold tuning is single-loop learning; rubric or model redesign is double-loop learning.
