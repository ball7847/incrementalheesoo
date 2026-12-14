"""Regression tests for source-only policy decision comparisons."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "growth-models" / "source_native_decision_metrics.py"
spec = importlib.util.spec_from_file_location("source_native_decision_metrics", SCRIPT)
metrics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metrics)

class SourceNativeDecisionMetricsTests(unittest.TestCase):
    def setUp(self):
        self.data = metrics.calculate()

    def test_source_only_and_not_auto_balance(self):
        self.assertFalse(self.data["meta"]["new_original_runtime_executed"])
        self.assertFalse(self.data["meta"]["automatic_balance_ready"])
        self.assertEqual(self.data["meta"]["model_level"], "M2")

    def test_shark_within_same_reset_horizon(self):
        s = self.data["shark"]
        self.assertAlmostEqual(s["p1_time_saved_seconds"], 4281.4, places=4)
        self.assertAlmostEqual(s["p1_time_reduction_pct"], 67.032, places=3)

    def test_ce_original_programs(self):
        c = self.data["ce"]
        self.assertAlmostEqual(c["money_ratio_memory_to_alternate"], 30.516818, places=5)
        self.assertEqual(c["money_per_second_ratio"], 63.0)
        self.assertIsNone(c["first_digit_two_alternate"])
        self.assertEqual(c["first_digit_two_memory"], 3.993)

    def test_dd_wallet_vs_rate_and_frontier(self):
        d = self.data["dd"]
        self.assertAlmostEqual(d["cutoff1200_to_reinvest_gold_balance_ratio"], 28.393367, places=5)
        self.assertAlmostEqual(d["cutoff1200_production_rate_reduction_pct"], 19.354839, places=5)
        self.assertEqual(d["first_dragon_seconds_both"], [165, 165])
        self.assertEqual((d["frontier_wealth_rate_count"], d["frontier_dragon_wealth_rate_count"]), (4, 5))

if __name__ == "__main__":
    unittest.main()
