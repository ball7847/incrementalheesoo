import copy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.structural_candidate_grid import evaluate_template_grid, generate_design_candidates
from balance.structural_design_portfolio import evaluate_design_portfolio


def fixture():
    return json.loads((Path(__file__).resolve().parents[1] /
                       "balance/examples/automatic-reset-design-grid.json").read_text(encoding="utf-8"))


class AutomaticResetPortfolioTests(unittest.TestCase):
    def test_three_stage_policy_dependent_reset_design(self):
        r = evaluate_template_grid(fixture())
        self.assertEqual(r["recommended_parameters"]["parameters"], {"threshold":"5"})
        p = r["portfolio_result"]
        self.assertFalse(p["baseline"]["qualified"])
        row = p["candidate_results"][0]
        self.assertTrue(row["qualified"])
        self.assertEqual([x["observed"] for x in row["policies"]["fast"]["goal_observations"]],
                         [Decimal(5),Decimal(5),Decimal(10)])
        self.assertEqual([x["observed"] for x in row["policies"]["slow"]["goal_observations"]],
                         [Decimal(12),Decimal(17)])
        self.assertFalse(row["ablations"][0]["without"]["qualified"])
        self.assertFalse(p["automatic_balance_ready"])

    def test_hybrid_and_fixed_equal(self):
        spec = fixture()
        fast = evaluate_template_grid(spec)["portfolio_result"]
        spec["portfolio"]["accelerated"] = False
        slow = evaluate_template_grid(spec)["portfolio_result"]
        self.assertEqual(fast["recommended_id"], slow["recommended_id"])
        for a,b in zip(fast["candidate_results"],slow["candidate_results"]):
            self.assertEqual(a["qualified"],b["qualified"])
            for key in a["policies"]:
                self.assertEqual(a["policies"][key]["goal_observations"],b["policies"][key]["goal_observations"])
                self.assertEqual(a["policies"][key]["automatic_reset_counts"],b["policies"][key]["automatic_reset_counts"])
                self.assertEqual(a["policies"][key]["terminal_balance"],b["policies"][key]["terminal_balance"])

    def test_mixed_reset_event_types_and_intervals(self):
        p = generate_design_candidates(fixture())["portfolio"]
        p["policies"] = [p["policies"][0]]
        p["policies"][0]["reset_schedule"] = [{"time":"12","id":"rebirth"}]
        # Candidate reaches the next manual opportunity after two automatic resets.
        # Require a lower explicit scheduled gate by using a reward-only reset.
        p["scenario"]["structure"]["resets"]["rebirth"]["requires"] = []
        for candidate in p["candidates"]:
            candidate["changes"][0]["definition"]["requires"] = []
            candidate["changes"][0]["definition"]["reward_amount"] = str(2 if candidate["id"].endswith("001") else 3)
        p["policies"][0]["automatic_reset_policy"][0].update(earliest_time="5",min_interval="5",max_executions=2)
        p["goals"] = [
            {"policy":"fast","type":"automatic_reset_cycle","id":"rebirth","occurrence":2,"target":"5","tolerance":"0"},
            {"policy":"fast","type":"any_reset_cycle","id":"rebirth","occurrence":3,"target":"2","tolerance":"0"},
            {"policy":"fast","type":"scheduled_reset","id":"rebirth","occurrence":1,"target":"12","tolerance":"0"}]
        report = evaluate_design_portfolio(p)
        row = report["baseline"]["policies"]["fast"]
        self.assertEqual([g["observed"] for g in row["goal_observations"]],[Decimal(5),Decimal(2),Decimal(12)])
        self.assertEqual(row["automatic_reset_counts"]["rebirth"],2)
        self.assertEqual(row["scheduled_reset_count"],1)

    def test_missing_new_reset_is_not_silently_ignored(self):
        p = generate_design_candidates(fixture())["portfolio"]
        del p["scenario"]["structure"]["resets"]["rebirth"]
        report = evaluate_design_portfolio(p)
        row = report["baseline"]["policies"]["fast"]
        self.assertEqual(row["status"],"ineligible_missing_scheduled_content")
        self.assertEqual(row["missing_scheduled_content"],["rebirth"])
        self.assertIsNone(row["automatic_reset_counts"])

    def test_bad_automatic_policy_and_occurrence(self):
        for change in ({"min_interval":"0"},{"id":"typo"},{"max_executions":0},{"earliest_time":"0.5"}):
            s = fixture()
            s["portfolio"]["policies"][0]["automatic_reset_policy"][0].update(change)
            with self.assertRaises(ValueError):
                evaluate_template_grid(s)
        s = fixture()
        s["portfolio"]["goals"][1]["occurrence"] = 1
        with self.assertRaises(ValueError):
            evaluate_template_grid(s)


if __name__ == "__main__":
    unittest.main()
