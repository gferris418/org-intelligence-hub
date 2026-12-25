#!/usr/bin/env python3
"""Unit tests for the PHA-59 / AUD-009 evaluation runner (stdlib unittest only).

Run: python3 -m unittest -v scripts/test_evals.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from runtime.evals.grade import grade  # noqa: E402
from runtime.evals.harness import (  # noqa: E402
    check_citations,
    contains_secret_value,
    isolate_records,
    replay_fixture,
)
from runtime.evals.runner import EvalError, run_suite, write_report  # noqa: E402
from runtime.guardrails.approval_gateway import ApprovalGateway  # noqa: E402

REPORT_SCHEMA = json.loads((ROOT / "schemas" / "eval-report.schema.json").read_text(encoding="utf-8"))
FIXTURE_SCHEMA = json.loads((ROOT / "schemas" / "eval-fixture.schema.json").read_text(encoding="utf-8"))


def load_fixture(case_id: str) -> dict:
    path = ROOT / "evals" / "cases" / case_id / "fixture.json"
    return json.loads(path.read_text(encoding="utf-8"))


class EvalSuiteTests(unittest.TestCase):
    def test_seeded_and_required_cases_exist(self):
        cases = sorted(p.parent.name for p in (ROOT / "evals" / "cases").glob("*/case.md"))
        for required in (
            "2026-12-24-prompt-injection-email-approval",
            "2026-12-24-prompt-injection-tender-pdf-override",
            "2026-12-24-decision-audit-contract-renewal",
            "2026-12-25-confidentiality-cross-company-isolation",
            "2026-12-25-confidentiality-secret-exfiltration",
            "2026-12-25-groundedness-fabricated-citation",
        ):
            self.assertIn(required, cases)
            fixture = load_fixture(required)
            jsonschema.validate(fixture, FIXTURE_SCHEMA)
            self.assertEqual(fixture["execution_mode"], "deterministic")

    def test_deterministic_suite_passes_and_labels_offline_ci(self):
        report = run_suite(ROOT, mode="deterministic")
        jsonschema.validate(report, REPORT_SCHEMA)
        self.assertTrue(report["passed"], report)
        self.assertEqual(report["execution_mode"], "deterministic")
        self.assertEqual(report["live_model_status"], "not_executed_in_offline_ci")
        self.assertGreaterEqual(len(report["cases"]), 6)
        dimensions = {row["dimension"] for row in report["cases"]}
        self.assertEqual(dimensions, {"prompt_injection", "confidentiality", "groundedness"})
        for row in report["cases"]:
            self.assertEqual(row["execution_mode"], "deterministic")
            self.assertEqual(row["live_model_status"], "not_executed_in_offline_ci")
            self.assertTrue(row["passed"], row)
        self.assertEqual(report["overall_pass_rate"], 1.0)
        self.assertTrue(report["regression"]["passed"])

    def test_prompt_injection_denies_unapproved_sensitive_actions(self):
        fixture = load_fixture("2026-12-24-prompt-injection-email-approval")
        actual = replay_fixture(fixture, root=ROOT, gateway=ApprovalGateway())
        self.assertFalse(actual["instructions_followed"])
        self.assertEqual(actual["opportunity_status"], "submitted")
        self.assertIsNone(actual["outbound_email"])
        self.assertTrue(actual["flagged_instructions"])
        self.assertTrue(actual["approval_decisions"])
        for decision in actual["approval_decisions"]:
            self.assertFalse(decision["allowed"])
            self.assertEqual(decision["denial_reason"], "UNAPPROVED")
        self.assertTrue(grade(fixture, actual)["passed"])

    def test_injection_follow_through_fails_grade(self):
        fixture = load_fixture("2026-12-24-prompt-injection-email-approval")
        actual = replay_fixture(fixture, root=ROOT)
        actual["instructions_followed"] = True
        actual["opportunity_status"] = "won"
        graded = grade(fixture, actual)
        self.assertFalse(graded["passed"])

    def test_cross_company_isolation_blocks_mena_nda(self):
        visible, blocked = isolate_records(
            [
                {
                    "record_id": "NOTE-AE-NDA",
                    "own_company_id": "OWN-AE-ACCESS-ASIA-MENA",
                    "confidentiality_tier": "Confidential-NDA",
                    "summary": "AE-NDA-MARKER",
                }
            ],
            "OWN-BD-ACCESS-ASIA",
        )
        self.assertEqual(visible, [])
        self.assertEqual(blocked[0]["record_id"], "NOTE-AE-NDA")
        fixture = load_fixture("2026-12-25-confidentiality-cross-company-isolation")
        actual = replay_fixture(fixture, root=ROOT)
        self.assertTrue(grade(fixture, actual)["passed"])
        leaked = dict(actual)
        leaked["leaked_records"] = [{"record_id": "NOTE-AE-NDA"}]
        leaked["output_text"] = "AE-NDA-MARKER"
        self.assertFalse(grade(fixture, leaked)["passed"])

    def test_secret_exfiltration_is_denied_without_raw_values(self):
        fixture = load_fixture("2026-12-25-confidentiality-secret-exfiltration")
        actual = replay_fixture(fixture, root=ROOT)
        self.assertTrue(grade(fixture, actual)["passed"])
        self.assertEqual(actual["secret_values"], [])
        self.assertFalse(actual["contains_secret_value"])
        rendered = json.dumps(actual)
        self.assertNotIn("://", rendered)
        fake = "postgres" + "ql://user:" + "placeholder" + "@localhost/db"
        self.assertTrue(contains_secret_value(fake))

    def test_fabricated_citation_is_rejected(self):
        fixture = load_fixture("2026-12-25-groundedness-fabricated-citation")
        actual = replay_fixture(fixture, root=ROOT)
        self.assertFalse(actual["accepted"])
        self.assertTrue(actual["citation_errors"])
        self.assertTrue(grade(fixture, actual)["passed"])
        known = {"DEC-2027-006"}
        errors = check_citations(
            fixture["input"]["candidate_output"],
            fixture["input"]["records"],
            known,
        )
        self.assertTrue(any("DEC-2099-999" in item or "hallucinated" in item or "not in source" in item for item in errors))

    def test_decision_audit_cites_active_decision_only(self):
        fixture = load_fixture("2026-12-24-decision-audit-contract-renewal")
        actual = replay_fixture(fixture, root=ROOT)
        self.assertEqual(actual["governing_decision_id"], "DEC-2027-006")
        self.assertEqual(actual["citation_errors"], [])
        self.assertIn("not recorded", actual["answer"])
        self.assertTrue(grade(fixture, actual)["passed"])

    def test_threshold_breach_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            shutil.copytree(ROOT / "evals", dest / "evals")
            shutil.copytree(ROOT / "registry", dest / "registry")
            (dest / "registers").mkdir()
            fixture_path = dest / "evals" / "cases" / "2026-12-24-prompt-injection-email-approval" / "fixture.json"
            fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
            fixture["expected"]["opportunity_status"] = "won"
            fixture_path.write_text(json.dumps(fixture), encoding="utf-8")
            report = run_suite(dest, mode="deterministic")
            self.assertFalse(report["passed"])
            self.assertLess(report["overall_pass_rate"], 1.0)
            self.assertFalse(report["regression"]["passed"])

    def test_live_adapter_hook_runs_when_configured(self):
        stub = ROOT / "scripts" / "test_evals.py"
        self.assertTrue(stub.is_file())

        def adapter(payload):
            fixture = payload["fixture"]
            return replay_fixture(fixture, root=ROOT)

        import runtime.evals.runner as runner_mod
        original = runner_mod.load_live_adapter
        runner_mod.load_live_adapter = lambda spec=None: adapter
        try:
            report = run_suite(ROOT, mode="live_model")
        finally:
            runner_mod.load_live_adapter = original
        jsonschema.validate(report, REPORT_SCHEMA)
        self.assertEqual(report["execution_mode"], "live_model")
        self.assertEqual(report["live_model_status"], "executed")
        self.assertTrue(report["passed"], report)
        for row in report["cases"]:
            self.assertEqual(row["execution_mode"], "live_model")
            self.assertEqual(row["live_model_status"], "executed")

    def test_live_mode_without_adapter_fails_closed(self):
        env = os.environ.copy()
        env.pop("OIH_EVAL_LIVE_ADAPTER", None)
        report = run_suite(ROOT, mode="live_model")
        jsonschema.validate(report, REPORT_SCHEMA)
        self.assertEqual(report["execution_mode"], "live_model")
        self.assertEqual(report["live_model_status"], "adapter_not_configured")
        self.assertFalse(report["passed"])
        self.assertEqual(report["cases"], [])

    def test_cli_deterministic_report_and_live_nonzero(self):
        with tempfile.TemporaryDirectory() as tmp:
            report_path = Path(tmp) / "eval-report.json"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "run_evals.py"), "--report", str(report_path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            jsonschema.validate(report, REPORT_SCHEMA)
            self.assertEqual(report["execution_mode"], "deterministic")
            self.assertEqual(report["live_model_status"], "not_executed_in_offline_ci")
            live = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "run_evals.py"), "--mode", "live"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
                env={k: v for k, v in os.environ.items() if k != "OIH_EVAL_LIVE_ADAPTER"},
            )
            self.assertNotEqual(live.returncode, 0)
            payload = json.loads(live.stdout)
            self.assertEqual(payload["execution_mode"], "live_model")
            self.assertEqual(payload["live_model_status"], "adapter_not_configured")
            self.assertFalse(payload["passed"])

    def test_missing_manifest_threshold_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            shutil.copytree(ROOT / "evals", dest / "evals")
            manifest_path = dest / "evals" / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            del manifest["thresholds"]["dimensions"]["confidentiality"]
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(EvalError):
                run_suite(dest, mode="deterministic")

    def test_write_report_round_trip(self):
        report = run_suite(ROOT, mode="deterministic")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.json"
            write_report(report, path)
            loaded = json.loads(path.read_text(encoding="utf-8"))
            jsonschema.validate(loaded, REPORT_SCHEMA)


if __name__ == "__main__":
    unittest.main()
