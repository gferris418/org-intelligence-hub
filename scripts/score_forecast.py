#!/usr/bin/env python3
"""Deterministic forecast error metrics and Reciprocal Rank Fusion (stdlib only).

Metrics (policies/forecasting-and-calibration.md):
  brier_score(p, outcome) = (p - outcome)^2, p in [0, 1], outcome in {0, 1}.
    Lists: mean over pairs.
  mae(pred, actual) = mean |pred - actual|.
  mape(pred, actual) = mean |pred - actual| / |actual| * 100; actual == 0 is refused
    (guard against division by zero) unless zero_actual="skip", which drops those pairs.
  days_error(predicted_date, actual_date) = predicted - actual in days (signed;
    positive = predicted later than actual). Absolute value also returned.
  rrf(lists, k=60): score(d) = sum over lists of 1 / (k + rank_in_list(d)), ranks start at 1.
    Ties broken by item id (ascending string order) for determinism.

CLI: python3 scripts/score_forecast.py [file.json]   (or JSON on stdin)
Input examples:
  {"metric": "brier_score", "predictions": [0.8, 0.3], "actuals": [1, 0]}
  {"metric": "mae", "predictions": [10, 12], "actuals": [11, 12]}
  {"metric": "mape", "predictions": [10], "actuals": [8], "zero_actual": "error"}
  {"metric": "days_error", "predicted": "2026-12-20", "actual": "2026-12-24"}
  {"metric": "rrf", "lists": [["a", "b"], ["b", "c"]], "k": 60}
Output: JSON with the metric name and value(s).
Errors print {"error": ...} to stderr and exit 2.
"""
import datetime as dt
import json
import math
import sys


class ForecastError(ValueError):
    """Raised for invalid input."""


def _num(x, name):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ForecastError(f"{name} must be a finite number")
    return float(x)


def _pairs(preds, acts):
    if not isinstance(preds, list) or not isinstance(acts, list):
        raise ForecastError("predictions and actuals must be lists")
    if len(preds) != len(acts):
        raise ForecastError("predictions and actuals must have the same length")
    if not preds:
        raise ForecastError("predictions and actuals must not be empty")
    return list(zip(preds, acts))


def brier_score(preds, acts):
    if not isinstance(preds, list):
        preds, acts = [preds], [acts]
    errs = []
    for p, o in _pairs(preds, acts):
        p = _num(p, "probability")
        if not 0.0 <= p <= 1.0:
            raise ForecastError(f"probability out of range 0..1: {p}")
        if isinstance(o, bool) or o not in (0, 1):
            raise ForecastError(f"outcome must be 0 or 1: {o!r}")
        errs.append((p - o) ** 2)
    return sum(errs) / len(errs)


def mae(preds, acts):
    if not isinstance(preds, list):
        preds, acts = [preds], [acts]
    errs = [abs(_num(p, "prediction") - _num(a, "actual")) for p, a in _pairs(preds, acts)]
    return sum(errs) / len(errs)


def mape(preds, acts, zero_actual="error"):
    if not isinstance(preds, list):
        preds, acts = [preds], [acts]
    if zero_actual not in ("error", "skip"):
        raise ForecastError('zero_actual must be "error" or "skip"')
    errs, skipped = [], 0
    for p, a in _pairs(preds, acts):
        p, a = _num(p, "prediction"), _num(a, "actual")
        if a == 0:
            if zero_actual == "error":
                raise ForecastError("mape is undefined when an actual value is 0")
            skipped += 1
            continue
        errs.append(abs(p - a) / abs(a) * 100.0)
    if not errs:
        raise ForecastError("mape undefined: every actual value is 0")
    return {"mape": sum(errs) / len(errs), "skipped_zero_actual": skipped}


def days_error(predicted, actual):
    try:
        p = dt.date.fromisoformat(str(predicted)[:10])
        a = dt.date.fromisoformat(str(actual)[:10])
    except ValueError:
        raise ForecastError("dates must be ISO 8601 (YYYY-MM-DD)")
    d = (p - a).days
    return {"days_error": d, "abs_days_error": abs(d)}


def rrf(lists, k=60):
    if not isinstance(lists, list) or not all(isinstance(l, list) for l in lists):
        raise ForecastError("lists must be a list of ranked lists")
    k = _num(k, "k")
    if k < 0:
        raise ForecastError("k must be >= 0")
    scores = {}
    for ranked in lists:
        seen = set()
        for rank, item in enumerate(ranked, start=1):
            if not isinstance(item, (str, int)) or isinstance(item, bool):
                raise ForecastError("ranked items must be strings or integers")
            key = str(item)
            if key in seen:
                raise ForecastError(f"duplicate item in one ranked list: {key}")
            seen.add(key)
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank)
    order = sorted(scores, key=lambda x: (-scores[x], x))
    return [{"id": x, "score": scores[x], "rank": i} for i, x in enumerate(order, start=1)]


def run(payload):
    if not isinstance(payload, dict):
        raise ForecastError("input must be a JSON object")
    m = payload.get("metric")
    if m == "brier_score":
        return {"metric": m, "brier_score": brier_score(payload.get("predictions"), payload.get("actuals"))}
    if m == "mae":
        return {"metric": m, "mae": mae(payload.get("predictions"), payload.get("actuals"))}
    if m == "mape":
        r = mape(payload.get("predictions"), payload.get("actuals"), payload.get("zero_actual", "error"))
        return {"metric": m, **r}
    if m == "days_error":
        return {"metric": m, **days_error(payload.get("predicted"), payload.get("actual"))}
    if m == "rrf":
        return {"metric": m, "k": payload.get("k", 60), "results": rrf(payload.get("lists"), payload.get("k", 60))}
    raise ForecastError("metric must be one of brier_score, mae, mape, days_error, rrf")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        raw = open(argv[0], encoding="utf-8").read() if argv else sys.stdin.read()
        print(json.dumps(run(json.loads(raw)), sort_keys=True))
    except (ForecastError, json.JSONDecodeError, OSError) as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
