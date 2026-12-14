"""Source TPT timing mismatch revealed by the engine's bounded surrogate.

A 50ms discrepancy is evidence AGAINST claiming original execution parity.
"""
from decimal import Decimal
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest

from balance.experiments import configured_run
from balance.goal_events import validate_goal, goal_times
from balance.model import build_model, load_config
from balance.observations import compare_observations

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "growth-models/tpt_to_balance_observations.py"
spec = importlib.util.spec_from_file_location("tpt_to_balance_observations", ADAPTER)
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)


class SourceTPTBoundedModelTests(unittest.TestCase):
    def config(self, policy):
        return load_config(ROOT / f"balance/examples/tpt-p11-surrogate-{policy}.json")

    def test_initial_vs_reset_balance_are_different(self):
        raw = self.config("buy-now")
        model = build_model(raw)
        self.assertEqual(model.currencies["points"].initial, Decimal(10))
        self.assertEqual(model.currencies["points"].reset_to, Decimal(0))
        result = configured_run(raw, record_samples=True)
        self.assertEqual(result["samples"][0]["balances"]["points"], Decimal(0))
        self.assertEqual(result["samples"][0]["balances"]["p_points"], Decimal(0))
        self.assertEqual(result["milestones"], {})
        self.assertEqual(result["events"][0]["type"], "prestige")
        self.assertEqual(result["events"][0]["time"], Decimal(0))

    def test_source_comparison_explicitly_exposes_one_tick_mismatch(self):
        for policy, expected_second in (("buy-now", Decimal("10")),
                                        ("buy-at2", Decimal("12"))):
            with self.subTest(policy=policy):
                raw = self.config(policy)
                ref = bridge.reference_for(policy)
                output = compare_observations(raw, ref)
                index = {row["label"]: row for row in output["rows"]}
                self.assertEqual(index["prestige:p#1"]["model_seconds"], Decimal(0))
                self.assertEqual(index["prestige:p#2"]["model_seconds"], expected_second)
                self.assertEqual(index["prestige:p#2"]["model_minus_reference_seconds"], Decimal("-0.05"))
                self.assertEqual(index["cycle:p#1"]["model_minus_reference_seconds"], Decimal("-0.05"))
                self.assertEqual(output["within_tolerance_count"], 2)
                self.assertEqual(output["time_mismatch_count"], 2)
                self.assertFalse(output["all_observed_rows_within_tolerance"])
                self.assertFalse(output["original_runtime_verified"])
                self.assertFalse(output["automatic_balance_ready"])

    def test_source_no_p11_right_censor_still_applies(self):
        report = compare_observations(self.config("no-p11"), bridge.reference_for("no-p11"))
        self.assertEqual(report["within_tolerance_count"], 1)
        self.assertEqual(report["censor_conflict_count"], 0)
        self.assertEqual(report["reference_coverage_complete"], False)
        self.assertTrue(all(row["outcome"] == "censor_compatible_unverified"
                            for row in report["rows"][1:]))

    def test_reset_initial_default_preserves_old_behaviour(self):
        raw = {
            "currencies": {"a": {"initial": "3", "rate": "1"}, "reward": {}},
            "prestiges": {"ascend": {"currency": "a", "threshold": "5",
                                     "reward": "reward", "exponent": "1",
                                     "reset_currencies": ["a"]}},
            "simulation": {"duration": "5", "step": "1",
                           "policy": {"mode": "priority", "priority": ["ascend"]}},
        }
        model = build_model(raw)
        self.assertIsNone(model.currencies["a"].reset_to)
        result = configured_run(raw, record_samples=False)
        events = [entry for entry in result["events"] if entry["type"] == "prestige"]
        self.assertEqual([event["time"] for event in events], [Decimal(2), Decimal(4)])
        raw["currencies"]["a"]["reset_to"] = "5"
        with self.assertRaisesRegex(ValueError, "remain ready immediately"):
            build_model(raw)

    def test_cli_actual_mismatch_and_policy_specific_contract(self):
        file = ROOT / "balance/examples/tpt-p11-surrogate-buy-now.json"
        with __import__("tempfile").TemporaryDirectory() as directory:
            ref = Path(directory) / "original.json"
            import json
            ref.write_text(json.dumps(bridge.reference_for("buy-now")), encoding="utf-8")
            cmd = [sys.executable, "-m", "balance", "compare-observations",
                   str(file), str(ref)]
            proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            result = json.loads(proc.stdout)
            self.assertEqual(result["time_mismatch_count"], 2)
            self.assertEqual(Decimal(result["rows"][2]["absolute_error_seconds"]), Decimal("0.05"))


if __name__ == "__main__":
    unittest.main()
