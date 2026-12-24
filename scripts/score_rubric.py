#!/usr/bin/env python3
"""Deterministic weighted opportunity fit score (stdlib only).

Matches policies/scoring-rubric.md (version 0.2, provisional):
  criteria and default weights:
    focus_fit 20, technical_capability_fit 20, supplier_access 20,
    buyer_history_relationship 15, timeline_feasibility 15, commercial_attractiveness 10
  each criterion is scored 0-5 (ordinal, whole or decimal numbers in range);
  fit score (0-100) = sum over criteria of (score / 5) * weight  (weights in percent),
  i.e. sum((score / 5) * (weight / 100) * 100).
  Unknown scores are NOT zero: a null/missing score yields fit_score null, status
  "incomplete", and lists the unknown criteria.

Bands (reporting convention, documented in policies/scoring-rubric.md):
  >= 80 strong, >= 60 moderate, >= 40 weak, < 40 poor.

Weights may be overridden with "weights" (percent, must sum to 100; or fractions
summing to 1, which are converted to percent). Invalid scales are refused.

CLI: python3 scripts/score_rubric.py [file.json]   (or JSON on stdin)
Input:  {"scores": {"focus_fit": 4, ...}, "weights": {... optional ...}}
Incomplete results also carry partial_score (weighted average over known criteria, 0-100)
and score_range [min_possible, max_possible].
Output: {"fit_score": float|null, "band": str|null, "status": "complete"|"incomplete",
         "unknown": [...], "weights": {...}, "contributions": {...}}
Errors print {"error": ...} to stderr and exit 2.
"""
import json
import math
import sys
from decimal import Decimal, ROUND_HALF_UP

DEFAULT_WEIGHTS = {
    "focus_fit": 20.0,
    "technical_capability_fit": 20.0,
    "supplier_access": 20.0,
    "buyer_history_relationship": 15.0,
    "timeline_feasibility": 15.0,
    "commercial_attractiveness": 10.0,
}
SCORE_MIN, SCORE_MAX = 0.0, 5.0


class RubricError(ValueError):
    """Raised for invalid input."""


def _is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _round2(x):
    return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def check_weights(weights=None):
    w = dict(DEFAULT_WEIGHTS if weights is None else weights)
    if set(w) != set(DEFAULT_WEIGHTS):
        raise RubricError("weights must name exactly the six rubric criteria: " + ", ".join(DEFAULT_WEIGHTS))
    for k, v in w.items():
        if not _is_number(v) or v < 0:
            raise RubricError(f"weight for {k} must be a non-negative number")
    total = sum(w.values())
    if math.isclose(total, 1.0, abs_tol=1e-9):
        w = {k: v * 100.0 for k, v in w.items()}
    elif not math.isclose(total, 100.0, abs_tol=1e-9):
        raise RubricError(f"weights must sum to 100 (or 1 as fractions); got {total}")
    return w


def band_for(score):
    if score >= 80:
        return "strong"
    if score >= 60:
        return "moderate"
    if score >= 40:
        return "weak"
    return "poor"


def score_rubric(scores, weights=None):
    if not isinstance(scores, dict):
        raise RubricError("scores must be an object")
    unknown_keys = set(scores) - set(DEFAULT_WEIGHTS)
    if unknown_keys:
        raise RubricError("unknown criteria: " + ", ".join(sorted(unknown_keys)))
    w = check_weights(weights)
    unknown = []
    contributions = {}
    for k in DEFAULT_WEIGHTS:
        s = scores.get(k)
        if s is None:
            unknown.append(k)
            contributions[k] = None
            continue
        if not _is_number(s):
            raise RubricError(f"score for {k} must be a number from 0 to 5, or null")
        if s < SCORE_MIN or s > SCORE_MAX:
            raise RubricError(f"score for {k} is outside the 0-5 scale: {s}")
        contributions[k] = (s / 5.0) * w[k]
    if unknown:
        # Partial view for early-stage opportunities (signal/hypothesis):
        #   partial_score = weighted average over the KNOWN criteria, scaled to 0-100
        #                   (null if every criterion is unknown)
        #   score_range   = [min_possible, max_possible]: known contributions plus 0 for
        #                   unknown criteria (min) or their full weight (max).
        known = [k for k in DEFAULT_WEIGHTS if k not in unknown]
        known_sum = sum(contributions[k] for k in known)
        known_weight = sum(w[k] for k in known)
        unknown_weight = sum(w[k] for k in unknown)
        partial = (known_sum / known_weight * 100.0) if known_weight > 0 else None
        return {"fit_score": None, "band": None, "status": "incomplete", "unknown": unknown,
                "partial_score": None if partial is None else _round2(partial),
                "score_range": [_round2(known_sum), _round2(min(100.0, known_sum + unknown_weight))],
                "weights": w, "contributions": contributions}
    total = sum(contributions.values())
    total = min(100.0, max(0.0, total))
    return {"fit_score": _round2(total), "band": band_for(total), "status": "complete",
            "unknown": [], "partial_score": _round2(total),
            "score_range": [_round2(total), _round2(total)], "weights": w,
            "contributions": {k: _round2(v) for k, v in contributions.items()}}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        raw = open(argv[0], encoding="utf-8").read() if argv else sys.stdin.read()
        payload = json.loads(raw)
        if not isinstance(payload, dict) or "scores" not in payload:
            raise RubricError('input must be a JSON object with "scores"')
        print(json.dumps(score_rubric(payload["scores"], payload.get("weights")), sort_keys=True))
    except (RubricError, json.JSONDecodeError, OSError) as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
