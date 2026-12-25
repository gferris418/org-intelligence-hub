#!/usr/bin/env python3
"""Run the PHA-59 / AUD-009 evaluation suite.

Default mode is deterministic offline replay. Live-model evaluation is opt-in
via --mode live and never implied by a CI run.

CLI:
  python3 scripts/run_evals.py
  python3 scripts/run_evals.py --mode deterministic --report eval-artifacts/eval-report.json
  python3 scripts/run_evals.py --mode live
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from runtime.evals.live import LiveAdapterError  # noqa: E402
from runtime.evals.runner import EvalError, run_suite, write_report  # noqa: E402


def parse_mode(value: str) -> str:
    if value in {"deterministic", "offline"}:
        return "deterministic"
    if value in {"live", "live_model"}:
        return "live_model"
    raise argparse.ArgumentTypeError("mode must be deterministic or live")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", default="deterministic", type=parse_mode)
    parser.add_argument("--report", default="")
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args(argv)
    try:
        report = run_suite(root=Path(args.root), mode=args.mode)
    except (EvalError, LiveAdapterError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc), "passed": False}), file=sys.stderr)
        return 2
    if args.report:
        write_report(report, Path(args.report))
    print(json.dumps({
        "passed": report["passed"],
        "execution_mode": report["execution_mode"],
        "live_model_status": report["live_model_status"],
        "overall_pass_rate": report["overall_pass_rate"],
        "cases": len(report["cases"]),
    }, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
