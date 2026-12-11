"""Validate original Calculator Evolution 240s purchase order outcomes and safeguards."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "games/ce/cpu-base-purchase-order-samples.json"


class CECpuBaseInvestmentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads(SOURCE.read_text(encoding="utf-8"))
        cls.rows = {p["policy"]: p for p in cls.result["scenarios"]}

    def test_source_scope_and_policy_horizon(self):
        self.assertEqual(self.result["start_state_provenance"], "game_initialization")
        self.assertEqual(self.result["model_level"], "M2")
        self.assertFalse(self.result["normal_play_verified"])
        self.assertFalse(self.result["independent_reference_crosscheck"])
        self.assertEqual(self.result["scheduler"]["step_ms"], 33)
        self.assertEqual(self.result["scheduler"]["horizon_ms"], 240000)
        self.assertEqual(set(self.rows), {"cpu-first", "base-first", "cpu-only", "base-only", "no-buy"})
        for row in self.rows.values():
            self.assertEqual(row["final"]["elapsed_ms"], 239976)
            self.assertTrue(row["checkpoints"])
            self.assertLessEqual(len(row["events"]), 2)

    def test_saving_priority_changes_first_purchase_times(self):
        cpu = self.rows["cpu-first"]
        base = self.rows["base-first"]
        self.assertEqual(cpu["first"]["cpuBought"], 129822)
        self.assertEqual(cpu["first"]["baseBought"], 136983)
        self.assertEqual(base["first"]["baseBought"], 134574)
        self.assertEqual(base["first"]["cpuBought"], 144111)
        self.assertEqual(base["first"]["cpuBought"] - cpu["first"]["baseBought"], 7128)
        self.assertEqual(cpu["buys"], {"cpu": 1, "base": 1})
        self.assertEqual(base["buys"], {"cpu": 1, "base": 1})
        self.assertEqual(cpu["final"]["money_per_second"], "0.0042")
        self.assertEqual(base["final"]["money_per_second"], "0.0042")
        self.assertAlmostEqual(
            float(cpu["final"]["money"]) - float(base["final"]["money"]),
            0.0300069, places=7)

    def test_incomplete_policies_retain_missing_purchases(self):
        only_cpu = self.rows["cpu-only"]
        only_base = self.rows["base-only"]
        neither = self.rows["no-buy"]
        self.assertIsNone(only_cpu["first"]["baseBought"])
        self.assertIsNone(only_base["first"]["cpuBought"])
        self.assertIsNone(neither["first"]["cpuBought"])
        self.assertIsNone(neither["first"]["baseBought"])
        self.assertEqual(only_cpu["final"]["money_per_second"], "0.0042")
        self.assertEqual(only_base["final"]["money_per_second"], "0.0021")


if __name__ == "__main__":
    unittest.main()
