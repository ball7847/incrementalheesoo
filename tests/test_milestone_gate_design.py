import unittest
from decimal import Decimal
from balance.milestone_gate_design import recommend_milestone_gate


class GateDesignTests(unittest.TestCase):
    def spec(self):
        return {
            "economy": {"currencies": {"ore": {"initial": "0", "rate": "2"}}},
            "currency": "ore", "milestone_id": "next_layer",
            "threshold_candidates": ["3", "6", "8", "12"],
            "target_seconds": "4", "window_before": "0", "window_after": "0",
            "duration": "10", "step": "1",
        }

    def test_exact_target_picks_original_candidate(self):
        report = recommend_milestone_gate(self.spec())
        self.assertEqual(report["status"], "qualified_hypothetical_candidate")
        self.assertEqual(report["recommended_milestone"]["threshold"], "8")
        self.assertEqual(report["recommended_milestone"]["expected_unlock_seconds"], Decimal(4))
        self.assertFalse(report["new_content_user_approved"])
        self.assertFalse(report["automatic_balance_ready"])

    def test_right_censored_and_none_if_not_qualified(self):
        spec = self.spec()
        spec["threshold_candidates"] = ["1000", "4"]
        spec["target_seconds"] = "8"
        report = recommend_milestone_gate(spec)
        self.assertEqual(report["status"], "no_qualified_candidate")
        self.assertIsNone(report["recommended_milestone"])
        self.assertTrue(report["tested_candidates"][0]["not_observed_within_horizon"])

    def test_reject_unapproved_guesses_or_bad_inputs(self):
        spec = self.spec()
        spec["threshold_candidates"] = ["3", "3"]
        with self.assertRaises(ValueError):
            recommend_milestone_gate(spec)
        spec = self.spec()
        spec["window_before"] = "5"
        with self.assertRaises(ValueError):
            recommend_milestone_gate(spec)
        spec = self.spec()
        spec["threshold_candidates"] = [0.5]
        with self.assertRaises(ValueError):
            recommend_milestone_gate(spec)


if __name__ == "__main__":
    unittest.main()
