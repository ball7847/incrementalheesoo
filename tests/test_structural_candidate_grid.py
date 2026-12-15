import copy
from decimal import Decimal
import json
from pathlib import Path
import tempfile
import unittest

from balance.structural_candidate_grid import generate_design_candidates, evaluate_template_grid, main


def fixture():
    return json.loads((Path(__file__).resolve().parents[1] /
                       "balance/examples/structural-candidate-grid.json").read_text(encoding="utf-8"))


class StructuralCandidateGridTests(unittest.TestCase):
    def test_bounded_grid_and_mixed_selection(self):
        spec = fixture()
        before = copy.deepcopy(spec)
        generated = generate_design_candidates(spec)
        self.assertEqual(spec, before)
        self.assertEqual(generated["enumerated_grid_count"], 6)
        self.assertEqual(generated["generated_candidate_count"], 6)
        result = evaluate_template_grid(spec)
        self.assertEqual(result["portfolio_result"]["recommended_id"], "C-mixed--001")
        self.assertEqual(result["recommended_parameters"], {"bundle":"C-mixed","parameters":{"interval":"1"}})
        self.assertFalse(result["automatic_balance_ready"])

    def test_new_layer_milestone_and_auto_joint_generation(self):
        spec = fixture()
        base = spec["portfolio"]
        base["scenario"]["economy"]["currencies"]["ore"]["rate"] = "2"
        base["policies"] = [base["policies"][1]]
        base["goals"] = [{"policy":"auto","type":"automatic_action","id":"auto_miner",
                          "occurrence":1,"target":"3","tolerance":"0"}]
        spec["bundles"] = [{"id":"chain","changes":[
            {"group":"milestones","id":"m","definition":{"requires":[
                {"type":"currency_at_least","id":"ore","value":"2"}],"effect":"flag_only"}},
            {"group":"layers","id":"upper","definition":{"requires":[
                {"type":"milestone_achieved","id":"m"}],"cost":{"ore":"2"}}},
            {"group":"automations","id":"auto_miner","definition":{"requires":[
                {"type":"layer_unlocked","id":"upper"}],"cost":{"ore":"1"},
                "target":"miner","operation":"purchase_action","interval":"1"}}
        ],"axes":[{"id":"price","change_index":1,"path":["cost","ore"],"values":["2","4"]},
                   {"id":"interval","change_index":2,"path":["interval"],"values":["1","2"]}]}]
        result = evaluate_template_grid(spec)
        portfolio = result["portfolio_result"]
        self.assertEqual(portfolio["recommended_id"],"chain--001")
        self.assertEqual(result["recommended_parameters"]["parameters"],{"price":"2","interval":"1"})
        self.assertEqual(portfolio["candidate_results"][0]["class"],"B")
        self.assertEqual(portfolio["candidate_results"][0]["policies"]["auto"]["goal_observations"][0]["observed"],Decimal(3))
        self.assertEqual(portfolio["recommended_scenario"]["structure"]["layers"]["upper"]["cost"]["ore"],"2")
        self.assertEqual(portfolio["candidate_results"][0]["ablations"][0]["status"],
                         "invalid_counterfactual_dependency")

    def test_list_path_and_exact_noops_and_duplicates(self):
        spec = fixture()
        base = spec["portfolio"]["scenario"]
        change = spec["bundles"][0]["changes"][0]
        spec["bundles"] = [{"id":"edit","changes":[change],
                            "axes":[{"id":"rate","change_index":0,"path":["rate"],"values":["1","2"]}]},
                           {"id":"same","changes":[change],"axes":[]}]
        result = generate_design_candidates(spec)
        self.assertEqual(result["generated_candidate_count"],1)
        self.assertEqual(result["portfolio"]["candidates"][0]["id"],"edit--002")
        self.assertEqual([r["reason"] for r in result["omitted"]],
                         ["exact_baseline_noop","exact_duplicate"])
        auto = fixture()["bundles"][1]["changes"][0]
        auto["definition"]["requires"] = [{"type":"currency_at_least","id":"ore","value":"1"}]
        spec["bundles"] = [{"id":"gate","changes":[auto],"axes":[
            {"id":"gate","change_index":0,"path":["requires",0,"value"],"values":["2","3"]}]}]
        result = generate_design_candidates(spec)
        self.assertEqual(result["portfolio"]["candidates"][1]["changes"][0]["definition"]["requires"][0]["value"],"3")
        self.assertEqual(base["economy"]["currencies"]["ore"]["rate"],"1")

    def test_overlap_unknown_paths_invalid_index_rejected(self):
        spec = fixture()
        spec["bundles"][0]["axes"][0]["path"] = ["missing"]
        with self.assertRaises(ValueError):
            generate_design_candidates(spec)
        spec = fixture()
        spec["bundles"][0]["axes"][0]["change_index"] = True
        with self.assertRaises(ValueError):
            generate_design_candidates(spec)
        spec = fixture()
        bundle = spec["bundles"][1]
        bundle["axes"] += [{"id":"whole","change_index":0,"path":["cost"],"values":[{"ore":"2"}]},
                           {"id":"nested","change_index":0,"path":["cost","ore"],"values":["2"]}]
        with self.assertRaisesRegex(ValueError,"Overlapping"):
            generate_design_candidates(spec)

    def test_grid_budget_fails_without_truncation(self):
        spec = fixture()
        spec["bundles"][0]["axes"][0]["values"] = [str(i) for i in range(12)]
        with self.assertRaisesRegex(ValueError,"Cartesian candidate budget"):
            generate_design_candidates(spec)

    def test_no_candidates_and_unknown_runtime_rule(self):
        spec = fixture()
        spec["bundles"] = [spec["bundles"][0]]
        spec["bundles"][0]["axes"][0]["values"] = ["1"]
        with self.assertRaisesRegex(ValueError,"No non-baseline"):
            generate_design_candidates(spec)
        spec = fixture()
        spec["bundles"][0]["changes"][0]["definition"]["arbitrary_rule"] = 1
        with self.assertRaises(ValueError):
            evaluate_template_grid(spec)

    def test_cli_json_and_qualification_boundary(self):
        source = Path(__file__).resolve().parents[1] / "balance/examples/structural-candidate-grid.json"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)/"report.json"
            main([str(source),"--output",str(output)])
            data = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(data["portfolio_result"]["recommended_id"],"C-mixed--001")
        self.assertFalse(data["new_content_user_approved"])
        self.assertIsNone(data["portfolio_result"]["human_clicks_saved"])


if __name__ == "__main__":
    unittest.main()
