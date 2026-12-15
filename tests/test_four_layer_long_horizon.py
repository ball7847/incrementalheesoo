from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.structural_design_portfolio import evaluate_design_portfolio
from balance.structural_scenario_cli import evaluate_structural_scenario


FIXTURE=Path(__file__).resolve().parents[1]/"balance/examples/four-layer-28day-integrated.json"


def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class FourLayerLongHorizonIntegrationTests(unittest.TestCase):
    def test_28_virtual_days_four_layers_and_speed_design(self):
        spec=fixture()
        untouched=deepcopy(spec)
        result=evaluate_design_portfolio(spec)
        self.assertEqual(spec,untouched)
        self.assertEqual(result["recommended_id"],"speed_factor_half")
        row=result["candidate_results"][0]
        self.assertTrue(row["qualified"])
        self.assertEqual(row["worst_policy_terminal_balance"],Decimal(2))
        goals=row["policies"]["upgrade_early"]["goal_observations"]
        self.assertTrue(all(g["qualified"] for g in goals))
        self.assertEqual([g["observed"] for g in goals],
                         [Decimal(x) for x in (86400,86410,129610,259210,604810,1209610,2419210,2419210)])
        run=row["policies"]["upgrade_early"]
        self.assertEqual(run["reset_counts"],{"rebirth":28,"ascend":4,"transcend":2})
        self.assertEqual(run["automation_speed_purchases"],{"decorator_auto":1})
        self.assertLessEqual(run["tick_evaluations"],1200)
        self.assertFalse(result["automatic_balance_ready"])
        self.assertFalse(result["original_game_parity_verified"])

    def test_short_scaled_fixed_vs_hybrid(self):
        spec=fixture()
        scenario=deepcopy(spec["scenario"])
        scenario["duration"]="300"
        scenario["structure"]["resets"]["rebirth"]["requires"][0]["value"]="10"
        scenario["structure"]["automations"]["decorator_auto"]["interval"]="20"
        scenario["structure"]["automations"]["decorator_auto"]["speed_upgrade"]["cost"]["ore"]="2"
        reset=deepcopy(spec["policies"][0]["automatic_reset_policy"])
        speed=[{"time":"12","id":"decorator_auto"}]
        kwargs={"automatic_reset_policy":reset,"speed_upgrade_schedule":speed}
        slow=evaluate_structural_scenario({**scenario,**kwargs,"accelerated":False})
        fast=evaluate_structural_scenario({**scenario,**kwargs,"accelerated":True})
        for key in ("event_timeline","final_state","reset_counts",
                    "automation_speed_levels","automation_speed_purchases","automatic_actions_executed"):
            self.assertEqual(slow[key],fast[key],key)
        self.assertEqual(slow["first_event_times_by_type"]["layer_unlock"]["star_layer"],Decimal(142))

    def test_no_real_world_time_claim(self):
        spec=fixture()
        self.assertEqual(spec["scenario"]["duration"],"2419210")
        r=evaluate_design_portfolio(spec)
        self.assertIsNone(r["human_clicks_saved"])
        self.assertFalse(r["new_content_user_approved"])


if __name__=="__main__":
    unittest.main()
