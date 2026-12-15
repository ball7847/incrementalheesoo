import json
from pathlib import Path
import unittest
from decimal import Decimal

from balance.automation_timing_search import recommend_automation_timing


ROOT = Path(__file__).resolve().parents[1]


class AutomationTimingSearchTests(unittest.TestCase):
    def spec(self):
        scenario = json.loads(
            (ROOT / "balance/examples/automation-lifecycle-two-policy.json").read_text())
        return {
            "scenario": scenario,
            "automation_id": "auto", "cost_currency": "ore",
            "cost_candidates": ["1", "3", "5"],
            "activation_target": "2", "effect_target": "4",
            "activation_tolerance": "0", "effect_tolerance": "0",
        }

    def test_pick_cost_matching_both_activation_and_effect(self):
        output = recommend_automation_timing(self.spec())
        self.assertEqual(output["status"], "qualified_hypothetical_candidate")
        self.assertEqual(output["recommended_cost"], "3")
        rows = {item["candidate_cost"]: item for item in output["candidate_results"]}
        self.assertEqual(rows["1"]["first_effect_seconds"], Decimal(3))
        self.assertEqual(rows["3"]["activation_seconds"], Decimal(2))
        self.assertEqual(rows["3"]["first_effect_seconds"], Decimal(4))
        self.assertEqual(rows["5"]["activation_seconds"], Decimal(3))
        self.assertFalse(output["new_content_user_approved"])

    def test_no_qualified_candidate_returns_null(self):
        s = self.spec()
        s["effect_target"] = "5"
        s["activation_target"] = "2"
        out = recommend_automation_timing(s)
        self.assertIsNone(out["recommended_cost"])
        self.assertEqual(out["status"], "no_qualified_candidate")

    def test_invalid_candidate_cost_rejected(self):
        for prices in (["3", "3"], ["0"], [0.5], []):
            spec = self.spec()
            spec["cost_candidates"] = prices
            with self.subTest(prices=prices), self.assertRaises(ValueError):
                recommend_automation_timing(spec)


if __name__ == "__main__":
    unittest.main()
