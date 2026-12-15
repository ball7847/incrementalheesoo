import copy
import json
from decimal import Decimal
from pathlib import Path
import unittest

from balance.structural_candidate_grid import evaluate_template_grid

FIXTURE=Path(__file__).resolve().parents[1]/"balance/examples/automatic-speed-design-grid.json"


def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class AutomationSpeedPortfolioTests(unittest.TestCase):
    def test_candidate_only_automation_speed_schedule(self):
        spec=fixture()
        untouched=copy.deepcopy(spec)
        result=evaluate_template_grid(spec)
        self.assertEqual(untouched,spec)
        p=result["portfolio_result"]
        self.assertEqual(p["baseline"]["policies"]["upgrader"]["status"],
                         "ineligible_missing_scheduled_content")
        self.assertEqual(p["baseline"]["policies"]["upgrader"]["missing_scheduled_content"],["auto"])
        self.assertEqual(p["candidate_results"][0]["policies"]["upgrader"]["automation_speed_purchases"],{"auto":1})
        self.assertEqual(p["candidate_results"][0]["policies"]["upgrader"]["goal_observations"][0]["observed"],Decimal(2))
        self.assertEqual(p["candidate_results"][0]["policies"]["idle"]["automation_speed_purchases"],{})
        self.assertFalse(p["original_game_parity_verified"])
        self.assertFalse(p["automatic_balance_ready"])

    def test_fixed_and_fast_candidate_parity(self):
        spec=fixture()
        fast=evaluate_template_grid(spec)["portfolio_result"]
        spec["portfolio"]["accelerated"]=False
        slow=evaluate_template_grid(spec)["portfolio_result"]
        self.assertEqual(fast["recommended_id"],slow["recommended_id"])
        for a,b in zip(fast["candidate_results"],slow["candidate_results"]):
            for pid in a["policies"]:
                self.assertEqual(a["policies"][pid]["goal_observations"],
                                 b["policies"][pid]["goal_observations"])
                self.assertEqual(a["policies"][pid]["terminal_balance"],
                                 b["policies"][pid]["terminal_balance"])

    def test_invalid_schedule_is_rejected(self):
        for row in ([{"time":"2.5","id":"auto"}],[{"time":"13","id":"auto"}],
                    [{"time":"2","id":"typo"}]):
            spec=fixture()
            spec["portfolio"]["policies"][0]["speed_upgrade_schedule"]=row
            with self.assertRaises(ValueError):
                evaluate_template_grid(spec)

    def test_speed_free_without_manual_or_paid_auto(self):
        spec=fixture()
        p=evaluate_template_grid(spec)["portfolio_result"]
        self.assertEqual(p["candidate_results"][0]["policies"]["upgrader"]["automatic_actions"],3)
        self.assertEqual(p["candidate_results"][0]["policies"]["idle"]["automatic_actions"],2)


if __name__=="__main__":
    unittest.main()
