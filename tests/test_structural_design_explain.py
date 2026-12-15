from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest
from balance.structural_design_explain import explain_design_portfolio

ROOT=Path(__file__).resolve().parents[1]

def fixture():
    return json.loads((ROOT/"balance/examples/structural-design-explain.json").read_text(encoding="utf-8"))


class DesignExplainTests(unittest.TestCase):
    def test_qualified_candidate_and_baseline_goal_direction(self):
        raw=fixture()
        untouched=deepcopy(raw)
        report=explain_design_portfolio(raw)
        self.assertEqual(raw,untouched)
        self.assertTrue(report["has_qualified_candidate"])
        self.assertEqual(report["recommended_id"],"speed_factor_half")
        rows={row["candidate_id"]:row for row in report["candidate_explanations"]}
        self.assertEqual(rows["speed_factor_half"]["class_counts"]["in_window"],8)
        self.assertGreater(rows["baseline"]["class_counts"]["too_late"],0)
        self.assertFalse(report["original_game_parity_verified"])
        self.assertIsNone(report["human_clicks_saved"])

    def test_unobserved_is_not_misclassified_as_late(self):
        raw=fixture()
        raw["portfolio"]["goals"][0]["occurrence"]=100
        result=explain_design_portfolio(raw)
        row=result["candidate_explanations"][1]["policies"]["upgrade_early"]["goals"][0]
        self.assertEqual(row["classification"],"right_censored")
        self.assertIsNone(row["signed_time_error"])
        self.assertFalse(result["has_qualified_candidate"])

    def test_early_outside_window_is_distinct(self):
        raw=fixture()
        raw["portfolio"]["goals"][0]["target"]="90000"
        result=explain_design_portfolio(raw)
        row=result["candidate_explanations"][1]["policies"]["upgrade_early"]["goals"][0]
        self.assertEqual(row["classification"],"too_early")
        self.assertEqual(row["signed_time_error"],Decimal(-3600))

    def test_wrong_contract_rejected(self):
        for raw in ({},[],{"portfolio":{},"pretend":True}):
            with self.assertRaises(ValueError):
                explain_design_portfolio(raw)
