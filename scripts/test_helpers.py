#!/usr/bin/env python3
"""Unit tests for the deterministic helper scripts (stdlib unittest only).

Run: python3 -m unittest scripts/test_helpers.py
"""
import io
import math
import json
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import normalize_source as ns  # noqa: E402
import score_rubric as sr  # noqa: E402
import score_forecast as sf  # noqa: E402


def cli(script, args=(), stdin=""):
    return subprocess.run([sys.executable, os.path.join(HERE, script), *args],
                          input=stdin, capture_output=True, text=True)


class NormalizeSourceTests(unittest.TestCase):
    def test_lowercase_scheme_host_and_tracking(self):
        self.assertEqual(
            ns.canonical_url("HTTPS://WWW.Example.COM/Tenders/123/?utm_source=x&fbclid=abc&id=7"),
            "https://www.example.com/Tenders/123?id=7")

    def test_default_ports_and_root_slash(self):
        self.assertEqual(ns.canonical_url("http://example.com:80/"), "http://example.com")
        self.assertEqual(ns.canonical_url("https://example.com:443/a/"), "https://example.com/a")
        self.assertEqual(ns.canonical_url("https://example.com:8443/a"), "https://example.com:8443/a")

    def test_fragment_and_param_order(self):
        self.assertEqual(ns.canonical_url("https://e.org/p?b=2&gclid=1&a=1#top"), "https://e.org/p?b=2&a=1")

    def test_content_hash_normalized(self):
        h1 = ns.content_hash("Hello   world\r\n")
        h2 = ns.content_hash("  Hello world ")
        self.assertEqual(h1, h2)
        self.assertRegex(h1, r"^[a-f0-9]{64}$")
        self.assertNotEqual(h1, ns.content_hash("hello world"))

    def test_invalid_urls(self):
        for bad in ["", "ftp://example.com/x", "example.com/x", "https://user:pw@example.com/", "https:///x"]:
            with self.assertRaises(ns.NormalizationError):
                ns.canonical_url(bad)

    def test_non_string_text(self):
        with self.assertRaises(ns.NormalizationError):
            ns.content_hash(5)

    def test_cli_flags_and_stdin(self):
        r = cli("normalize_source.py", ["--url", "https://A.com/?utm_medium=e", "--text", "x"])
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["canonical_url"], "https://a.com")
        self.assertTrue(re.match(r"^[a-f0-9]{64}$", out["content_hash"]))
        r = cli("normalize_source.py", stdin=json.dumps({"text": "abc"}))
        self.assertEqual(json.loads(r.stdout), {"content_hash": ns.content_hash("abc")})

    def test_cli_error(self):
        r = cli("normalize_source.py")
        self.assertEqual(r.returncode, 2)
        r = cli("normalize_source.py", ["--url", "mailto:a@b.c"])
        self.assertEqual(r.returncode, 2)
        self.assertIn("error", json.loads(r.stderr))


FULL = {"focus_fit": 5, "technical_capability_fit": 4, "supplier_access": 3,
        "buyer_history_relationship": 2, "timeline_feasibility": 5, "commercial_attractiveness": 0}


class ScoreRubricTests(unittest.TestCase):
    def test_default_weights_sum(self):
        self.assertEqual(sum(sr.DEFAULT_WEIGHTS.values()), 100.0)

    def test_perfect_and_zero(self):
        self.assertEqual(sr.score_rubric({k: 5 for k in FULL})["fit_score"], 100.0)
        r = sr.score_rubric({k: 0 for k in FULL})
        self.assertEqual(r["fit_score"], 0.0)
        self.assertEqual(r["band"], "poor")

    def test_weighted_value(self):
        # 20 + 16 + 12 + 6 + 15 + 0 = 69
        r = sr.score_rubric(FULL)
        self.assertEqual(r["fit_score"], 69.0)
        self.assertEqual(r["band"], "moderate")
        self.assertEqual(r["status"], "complete")

    def test_unknown_is_not_zero(self):
        s = dict(FULL)
        s["supplier_access"] = None
        r = sr.score_rubric(s)
        self.assertIsNone(r["fit_score"])
        self.assertEqual(r["status"], "incomplete")
        self.assertEqual(r["unknown"], ["supplier_access"])
        del s["focus_fit"]
        self.assertIn("focus_fit", sr.score_rubric(s)["unknown"])

    def test_fraction_weights(self):
        frac = {k: v / 100 for k, v in sr.DEFAULT_WEIGHTS.items()}
        self.assertEqual(sr.score_rubric(FULL, frac)["fit_score"], 69.0)

    def test_invalid_inputs(self):
        for bad in [6, -1, "3", True]:
            s = dict(FULL, focus_fit=bad)
            with self.assertRaises(sr.RubricError):
                sr.score_rubric(s)
        with self.assertRaises(sr.RubricError):
            sr.score_rubric(dict(FULL, extra=1))
        with self.assertRaises(sr.RubricError):
            sr.score_rubric(FULL, dict(sr.DEFAULT_WEIGHTS, focus_fit=30))
        with self.assertRaises(sr.RubricError):
            sr.score_rubric([1, 2])

    def test_bands(self):
        self.assertEqual([sr.band_for(x) for x in (80, 60, 40, 39.99)],
                         ["strong", "moderate", "weak", "poor"])

    def test_cli(self):
        r = cli("score_rubric.py", stdin=json.dumps({"scores": FULL}))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["fit_score"], 69.0)
        r = cli("score_rubric.py", stdin=json.dumps({"scores": dict(FULL, focus_fit=9)}))
        self.assertEqual(r.returncode, 2)


class ScoreForecastTests(unittest.TestCase):
    def test_brier(self):
        self.assertAlmostEqual(sf.brier_score(0.8, 1), 0.04)
        self.assertAlmostEqual(sf.brier_score([0.8, 0.3], [1, 0]), (0.04 + 0.09) / 2)

    def test_brier_invalid(self):
        for p, o in [(1.2, 1), (-0.1, 0), (0.5, 2), (0.5, True)]:
            with self.assertRaises(sf.ForecastError):
                sf.brier_score(p, o)
        with self.assertRaises(sf.ForecastError):
            sf.brier_score([0.5], [1, 0])
        with self.assertRaises(sf.ForecastError):
            sf.brier_score([], [])

    def test_mae(self):
        self.assertAlmostEqual(sf.mae([10, 12], [11, 12]), 0.5)

    def test_mape_and_zero_guard(self):
        self.assertAlmostEqual(sf.mape([10], [8])["mape"], 25.0)
        with self.assertRaises(sf.ForecastError):
            sf.mape([10, 1], [8, 0])
        r = sf.mape([10, 1], [8, 0], zero_actual="skip")
        self.assertAlmostEqual(r["mape"], 25.0)
        self.assertEqual(r["skipped_zero_actual"], 1)
        with self.assertRaises(sf.ForecastError):
            sf.mape([1], [0], zero_actual="skip")

    def test_days_error(self):
        self.assertEqual(sf.days_error("2026-12-20", "2026-12-24"), {"days_error": -4, "abs_days_error": 4})
        with self.assertRaises(sf.ForecastError):
            sf.days_error("soon", "2026-12-24")

    def test_rrf(self):
        res = sf.rrf([["a", "b", "c"], ["b", "c", "d"]])
        scores = {x["id"]: x["score"] for x in res}
        self.assertAlmostEqual(scores["b"], 1 / 62 + 1 / 61)
        self.assertEqual(res[0]["id"], "b")
        self.assertEqual(res[0]["rank"], 1)

    def test_rrf_tie_break_and_errors(self):
        res = sf.rrf([["b"], ["a"]])
        self.assertEqual([x["id"] for x in res], ["a", "b"])
        with self.assertRaises(sf.ForecastError):
            sf.rrf([["a", "a"]])
        with self.assertRaises(sf.ForecastError):
            sf.rrf([["a"]], k=-1)

    def test_cli(self):
        r = cli("score_forecast.py", stdin=json.dumps({"metric": "brier_score", "predictions": [0.8], "actuals": [1]}))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertAlmostEqual(json.loads(r.stdout)["brier_score"], 0.04)
        r = cli("score_forecast.py", stdin=json.dumps({"metric": "rrf", "lists": [["a"], ["a"]]}))
        self.assertEqual(len(json.loads(r.stdout)["results"]), 1)
        r = cli("score_forecast.py", stdin=json.dumps({"metric": "nope"}))
        self.assertEqual(r.returncode, 2)


class PartialScoreTests(unittest.TestCase):
    def test_partial_score_and_range(self):
        s = dict(FULL)
        s["commercial_attractiveness"] = None  # weight 10
        r = sr.score_rubric(s)
        self.assertEqual(r["status"], "incomplete")
        self.assertIsNone(r["fit_score"])
        # known contributions: 20 + 16 + 12 + 6 + 15 = 69 over known weight 90
        self.assertAlmostEqual(r["partial_score"], round(69 / 90 * 100, 2))
        self.assertEqual(r["score_range"], [69.0, 79.0])

    def test_all_unknown(self):
        r = sr.score_rubric({k: None for k in FULL})
        self.assertEqual(r["status"], "incomplete")
        self.assertIsNone(r["partial_score"])
        self.assertEqual(r["score_range"], [0.0, 100.0])

    def test_complete_has_partial_fields(self):
        r = sr.score_rubric(FULL)
        self.assertEqual(r["partial_score"], 69.0)
        self.assertEqual(r["score_range"], [69.0, 69.0])

    def test_cli_partial(self):
        s = dict(FULL, supplier_access=None)
        r = cli("score_rubric.py", stdin=json.dumps({"scores": s}))
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertIn("partial_score", out)
        self.assertEqual(len(out["score_range"]), 2)


class LogLossAndExactMatchTests(unittest.TestCase):
    def test_log_loss(self):
        self.assertAlmostEqual(sf.log_loss(0.8, 1), -math.log(0.8))
        self.assertAlmostEqual(sf.log_loss([0.8, 0.3], [1, 0]),
                               (-math.log(0.8) - math.log(0.7)) / 2)

    def test_log_loss_clipping(self):
        self.assertTrue(math.isfinite(sf.log_loss(0.0, 1)))
        self.assertAlmostEqual(sf.log_loss(1.0, 1), -math.log(1 - 1e-15), places=12)
        self.assertAlmostEqual(sf.log_loss(0.0, 0), 0.0, places=12)

    def test_log_loss_invalid(self):
        for p_, o in [(1.5, 1), (0.5, 2), (0.5, True)]:
            with self.assertRaises(sf.ForecastError):
                sf.log_loss(p_, o)

    def test_exact_match(self):
        self.assertEqual(sf.exact_match(" Won ", "won"), 1.0)
        self.assertEqual(sf.exact_match("lost", "no_bid"), 0.0)
        self.assertEqual(sf.exact_match(3, 3), 1.0)
        self.assertEqual(sf.exact_match(["Won", "lost"], ["won", "no_bid"]), 0.5)

    def test_exact_match_invalid(self):
        with self.assertRaises(sf.ForecastError):
            sf.exact_match(None, "won")

    def test_cli_new_metrics(self):
        r = cli("score_forecast.py", stdin=json.dumps({"metric": "log_loss", "predictions": [0.8], "actuals": [1]}))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertAlmostEqual(json.loads(r.stdout)["log_loss"], -math.log(0.8))
        r = cli("score_forecast.py", stdin=json.dumps({"metric": "exact_match", "predictions": "Won", "actuals": "won"}))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["exact_match"], 1.0)


class TopologyTests(unittest.TestCase):
    def test_missing_and_ambiguous_routes(self):
        from validate_topology import select_binding
        rows = [{"own_company_id": "*", "priority": 100, "instance_id": "A"}]
        self.assertIsNone(select_binding([], {"own_company_id": "OWN-X"}, ["own_company_id"]))
        self.assertIsNone(select_binding(rows + rows, {"own_company_id": "OWN-X"}, ["own_company_id"]))
        self.assertIsNone(select_binding(rows, {}, ["own_company_id"]))

    def test_unknown_sensitivity_denied(self):
        from validate_topology import select_binding
        self.assertIsNone(select_binding([{"priority": 1}], {"sensitivity": "unknown"}, ["sensitivity"]))

    def test_specificity_before_priority(self):
        from validate_topology import select_binding
        rows = [{"own_company_id": "*", "priority": 1, "instance_id": "A"},
                {"own_company_id": "OWN-X", "priority": 100, "instance_id": "B"}]
        self.assertEqual(select_binding(rows, {"own_company_id": "OWN-X"}, ["own_company_id"])["instance_id"], "B")

    def test_sensitive_requires_authorization(self):
        from validate_topology import select_binding
        rows = [{"sensitivity": ["Restricted"], "priority": 1, "instance_id": "A"}]
        self.assertIsNone(select_binding(rows, {"sensitivity": "Restricted"}, ["sensitivity"]))
        self.assertIsNotNone(select_binding(rows, {"sensitivity": "Restricted"}, ["sensitivity"], authorized=True))




class NeonConnectivityTests(unittest.TestCase):
    def test_manual_dispatch_fails_closed_off_main(self):
        from pathlib import Path
        import yaml
        workflow = Path(HERE).parent / ".github" / "workflows" / "neon-connectivity.yml"
        job = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]["connectivity"]
        self.assertNotIn("if", job, "job-level condition can skip verification and report green")
        guard, check = job["steps"][:2]
        self.assertEqual(guard["if"], "github.ref != 'refs/heads/main'")
        self.assertNotIn("env", guard)
        self.assertNotEqual(subprocess.run(["bash", "-c", guard["run"]],
                                          capture_output=True).returncode, 0)
        self.assertEqual(check["if"], "github.ref == 'refs/heads/main'")
        self.assertIn("NEON_API_KEY", check["env"])


if __name__ == "__main__":
    unittest.main()
