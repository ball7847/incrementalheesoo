import copy
import json
from pathlib import Path
import unittest
from balance.sparse_window_design_portfolio import evaluate_sparse_design_portfolio

P=Path(__file__).resolve().parents[1]/"balance/examples/sparse-window-design-portfolio.json"
def fixture():return json.loads(P.read_text(encoding="utf-8"))

class SparseWindowDesignPortfolioTests(unittest.TestCase):
    def test_two_designs_inside_interval_without_midpoint(self):
        data=fixture();before=copy.deepcopy(data)
        result=evaluate_sparse_design_portfolio(data)
        self.assertEqual(data,before)
        rows={row["id"]:row for row in result["candidate_results"]}
        self.assertFalse(rows["baseline"]["sparse_window_qualified"])
        self.assertTrue(rows["add_auto"]["sparse_window_qualified"])
        self.assertTrue(rows["mixed"]["sparse_window_qualified"])
        self.assertEqual(result["recommended_id"],"mixed")
        self.assertFalse(result["event_midpoints_invented"])
        self.assertFalse(result["original_game_parity_verified"])

    def test_narrow_window_rejects_late_candidate(self):
        data=fixture()
        data["reference"]["checkpoints"][-1]["time"]="2"
        r=evaluate_sparse_design_portfolio(data)
        rows={row["id"]:row for row in r["candidate_results"]}
        self.assertEqual(rows["add_auto"]["observations"][1]["status"],"model_too_late")
        self.assertTrue(rows["mixed"]["sparse_window_qualified"])

    def test_censored_target_cannot_be_certified(self):
        data=fixture()
        data["reference"]["checkpoints"][-1]["flags"]["auto"]=False
        r=evaluate_sparse_design_portfolio(data)
        self.assertIsNone(r["recommended_id"])
        self.assertEqual(r["fully_observed_compatible_ids"],[])

    def test_bad_time_contract_or_goal_mapping_rejected(self):
        data=fixture()
        data["reference"]["time_axis"]="wall_elapsed_seconds"
        with self.assertRaises(ValueError):
            evaluate_sparse_design_portfolio(data)
        data=fixture()
        data["bindings"].pop()
        with self.assertRaises(ValueError):
            evaluate_sparse_design_portfolio(data)
        data=fixture()
        data["bindings"][0]["type"]="reset_cycle"
        with self.assertRaises(ValueError):
            evaluate_sparse_design_portfolio(data)
