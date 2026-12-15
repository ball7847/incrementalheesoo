import copy
import json
from pathlib import Path
import unittest

from balance.marginal_contribution_audit import audit_marginal_contributions

PATH = Path(__file__).resolve().parents[1] / "balance/examples/structural-design-portfolio.json"


def fixture():
    return {"portfolio": json.loads(PATH.read_text(encoding="utf-8"))}


class MarginalContributionAuditTests(unittest.TestCase):
    def test_mixed_reports_real_goal_time_delta_and_censor(self):
        spec = fixture()
        original = copy.deepcopy(spec)
        result = audit_marginal_contributions(spec)
        self.assertEqual(spec, original)
        self.assertFalse(result["original_game_parity_verified"])
        rows = {r["candidate_id"]: r for r in result["candidates"]}
        mixed = rows["mixed"]["ablation_results"]
        self.assertEqual(len(mixed), 2)
        self.assertEqual(str(mixed[0]["policies"][1]["goal_time_deltas"][0]["delta"]), "-1")
        self.assertFalse(mixed[1]["all_policy_comparisons_available"])
        self.assertNotEqual(mixed[1]["status"], "no_change_detected")

    def test_invalid_dependency_not_zero(self):
        spec = fixture()
        p = spec["portfolio"]
        p["candidates"] = [{"id": "chain", "changes": [
            {"group": "layers", "id": "upper", "definition": {"requires": []}},
            {"group": "automations", "id": "auto_miner", "definition": {
                "requires": [{"type": "layer_unlocked", "id": "upper"}],
                "cost": {"ore": "1"}, "operation": "purchase_action",
                "target": "miner", "interval": "1"}}]}]
        result = audit_marginal_contributions(spec)
        row = result["candidates"][0]["ablation_results"][0]
        self.assertEqual(row["status"], "invalid_counterfactual_dependency")
        self.assertIsNone(row["observed_difference"])

    def test_reject_disabled_ablation_and_wrong_contract(self):
        spec = fixture()
        spec["portfolio"]["ablate"] = False
        with self.assertRaisesRegex(ValueError, "ablate=true"):
            audit_marginal_contributions(spec)
        for value in ({}, [], {"portfolio": {}, "invented": 1}):
            with self.assertRaises(ValueError):
                audit_marginal_contributions(value)

    def test_censored_ablation_is_not_zero(self):
        result = audit_marginal_contributions(fixture())
        row = next(x for x in result["candidates"] if x["candidate_id"] == "mixed")
        removed_automation = row["ablation_results"][1]
        self.assertFalse(removed_automation["all_policy_comparisons_available"])
        self.assertTrue(any(
            any(g["delta"] is None for g in p["goal_time_deltas"])
            for p in removed_automation["policies"]
            if p["goal_time_deltas"] is not None))
        self.assertNotEqual(removed_automation["status"], "no_change_detected")

if __name__ == "__main__":
    unittest.main()
