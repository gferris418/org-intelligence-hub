# Forecast Register

One Markdown file per forecast: `FCST-<YEAR>-<SEQ>.md` (for example `FCST-2026-0001.md`), created from `templates/forecast.md` and following `policies/forecasting-and-calibration.md`.

## Pre-Neon home

Neon is live (independently verified schema v15 as of 2026-12-25 ~02:50 UTC / 08:50 UTC+6), but Git to Neon sync is not configured yet, so this folder remains the Git home for forecast records. **Git is the sole source of truth** for `FCST-*` records. Once sync is configured, records sync one way, Git to Neon (`forecasts` table). The prediction and `factor_snapshot` are never rewritten; resolution is appended (see `db/README.md`).

## Rules

- Use the frontmatter fields in `templates/forecast.md`; `forecast_id` matches `^FCST-[0-9]{4}-[0-9]{4,}`.
- Tag `own_company_id`, `country_code`, `sector`, `domain`, and `industry`.
- Score resolved forecasts with `scripts/score_forecast.py` (`brier_score`, `mae`, `mape`, `log_loss`, `days_error`, `exact_match`).
- Do not store `Confidential-NDA` or `Restricted` bodies here; use canonical IDs and sanitized status (`policies/security-approvals.md`).

## Sequence

Next sequence for 2026: `0001` (no forecasts recorded yet).
