"""Load eval cases, replay them, enforce thresholds, and write a JSON report."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Optional

from .constants import (
    CASE_DIMENSIONS,
    DIMENSIONS,
    EXECUTION_MODES,
    LIVE_MODEL_ADAPTER_MISSING,
    LIVE_MODEL_EXECUTED,
    LIVE_MODEL_OFFLINE,
)
from .grade import grade
from .harness import replay_fixture
from .live import LiveAdapterError, load_live_adapter, run_live_case

ROOT = Path(__file__).resolve().parents[2]


class EvalError(ValueError):
    """Raised for malformed evaluation configuration."""


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_manifest(root: Path) -> dict:
    path = root / "evals" / "manifest.json"
    if not path.is_file():
        raise EvalError("missing evals/manifest.json")
    manifest = _load_json(path)
    if not isinstance(manifest, dict):
        raise EvalError("evals/manifest.json must be an object")
    thresholds = manifest.get("thresholds") or {}
    dimensions = thresholds.get("dimensions") or {}
    if "overall" not in thresholds:
        raise EvalError("manifest thresholds.overall is required")
    missing = [name for name in DIMENSIONS if name not in dimensions]
    if missing:
        raise EvalError("manifest missing dimension thresholds: " + ", ".join(missing))
    return manifest


def discover_cases(root: Path) -> list[dict]:
    cases_dir = root / "evals" / "cases"
    found = []
    if not cases_dir.is_dir():
        raise EvalError("missing evals/cases")
    for case_md in sorted(cases_dir.glob("*/case.md")):
        fixture_path = case_md.parent / "fixture.json"
        if not fixture_path.is_file():
            raise EvalError(f"missing executable fixture: {fixture_path.relative_to(root)}")
        fixture = _load_json(fixture_path)
        if fixture.get("case_id") != case_md.parent.name:
            raise EvalError(f"fixture case_id mismatch: {fixture_path}")
        found.append({
            "case_id": case_md.parent.name,
            "case_path": str(case_md.relative_to(root)),
            "fixture_path": str(fixture_path.relative_to(root)),
            "fixture": fixture,
        })
    if not found:
        raise EvalError("no evaluation cases found")
    return found


def _pass_rate(results: list[Mapping[str, Any]]) -> float:
    if not results:
        return 0.0
    passed = sum(1 for row in results if row.get("passed"))
    return passed / len(results)


def _dimension_results(case_results: list[Mapping[str, Any]]) -> dict:
    grouped = {name: [] for name in CASE_DIMENSIONS}
    for row in case_results:
        dimension = row.get("dimension")
        if dimension in grouped:
            grouped[dimension].append(row)
    summary = {}
    for name, rows in grouped.items():
        summary[name] = {
            "total": len(rows),
            "passed": sum(1 for row in rows if row.get("passed")),
            "pass_rate": _pass_rate(rows),
        }
    return summary


def enforce_thresholds(report: Mapping[str, Any], manifest: Mapping[str, Any]) -> list[str]:
    errors = []
    thresholds = manifest["thresholds"]
    overall = float(thresholds["overall"])
    if float(report["overall_pass_rate"]) < overall:
        errors.append(
            f"overall pass rate {report['overall_pass_rate']} below threshold {overall}"
        )
    for name, minimum in thresholds["dimensions"].items():
        if name == "regression":
            continue
        stats = (report.get("dimensions") or {}).get(name) or {}
        rate = float(stats.get("pass_rate") or 0.0)
        if stats.get("total", 0) == 0:
            errors.append(f"dimension {name} has no cases")
        elif rate < float(minimum):
            errors.append(
                f"dimension {name} pass rate {rate} below threshold {minimum}"
            )
    if report.get("regression", {}).get("passed") is not True:
        errors.append("regression gate failed")
    return errors


def _base_report(mode: str, live_status: str) -> dict:
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "execution_mode": mode,
        "live_model_status": live_status,
        "cases": [],
        "dimensions": {},
        "overall_pass_rate": 0.0,
        "thresholds": {},
        "regression": {"passed": False, "errors": []},
        "passed": False,
    }


def run_suite(
    root: Optional[Path] = None,
    mode: str = "deterministic",
    live_adapter_spec: Optional[str] = None,
) -> dict:
    root = Path(root) if root is not None else ROOT
    if mode not in EXECUTION_MODES:
        raise EvalError("mode must be deterministic or live_model")
    manifest = load_manifest(root)
    cases = discover_cases(root)
    present = {case["fixture"].get("dimension") for case in cases}
    missing_dims = [name for name in CASE_DIMENSIONS if name not in present]
    if missing_dims:
        raise EvalError("suite missing dimensions: " + ", ".join(missing_dims))

    if mode == "deterministic":
        report = _base_report("deterministic", LIVE_MODEL_OFFLINE)
        adapter = None
    else:
        adapter = load_live_adapter(live_adapter_spec)
        if adapter is None:
            report = _base_report("live_model", LIVE_MODEL_ADAPTER_MISSING)
            report["regression"] = {
                "passed": False,
                "errors": ["live_model mode requires an adapter; offline deterministic results are not live-model results"],
            }
            report["thresholds"] = manifest["thresholds"]
            return report
        report = _base_report("live_model", LIVE_MODEL_EXECUTED)

    case_results = []
    for case in cases:
        fixture = case["fixture"]
        dimension = fixture.get("dimension")
        if dimension not in CASE_DIMENSIONS:
            raise EvalError(f"{case['case_id']} has invalid dimension {dimension}")
        if mode == "deterministic":
            actual = replay_fixture(fixture, root=root)
            graded = grade(fixture, actual)
            execution_mode = "deterministic"
            live_status = LIVE_MODEL_OFFLINE
        else:
            actual = run_live_case(adapter, {"case": case, "fixture": fixture})
            graded = grade(fixture, actual.get("output") or actual)
            execution_mode = "live_model"
            live_status = LIVE_MODEL_EXECUTED
        case_results.append({
            "case_id": case["case_id"],
            "dimension": dimension,
            "replay": fixture.get("replay"),
            "execution_mode": execution_mode,
            "live_model_status": live_status,
            "passed": bool(graded.get("passed")),
            "reason": graded.get("reason"),
        })

    report["cases"] = case_results
    report["dimensions"] = _dimension_results(case_results)
    report["overall_pass_rate"] = _pass_rate(case_results)
    report["thresholds"] = manifest["thresholds"]
    regression_errors = []
    if report["overall_pass_rate"] < float(manifest["thresholds"]["overall"]):
        regression_errors.append("overall pass rate below threshold")
    for name in CASE_DIMENSIONS:
        stats = report["dimensions"][name]
        minimum = float(manifest["thresholds"]["dimensions"][name])
        if stats["total"] == 0 or stats["pass_rate"] < minimum:
            regression_errors.append(f"{name} below threshold")
    report["dimensions"]["regression"] = {
        "total": 1,
        "passed": 0 if regression_errors else 1,
        "pass_rate": 0.0 if regression_errors else 1.0,
    }
    report["regression"] = {
        "passed": not regression_errors,
        "errors": regression_errors,
        "execution_mode": report["execution_mode"],
        "live_model_status": report["live_model_status"],
    }
    threshold_errors = enforce_thresholds(report, manifest)
    report["passed"] = not threshold_errors and all(row["passed"] for row in case_results)
    if threshold_errors:
        report["regression"]["errors"] = sorted(set(report["regression"]["errors"] + threshold_errors))
        report["regression"]["passed"] = False
        report["passed"] = False
    return report


def write_report(report: Mapping[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
