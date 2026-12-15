import copy
from decimal import Decimal
import json
from pathlib import Path
import unittest
from balance.structural_scenario_cli import evaluate_structural_scenario

FIXTURE=Path(__file__).resolve().parents[1]/"balance/examples/dynamic-reward-four-layer-28days.json"

def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))

class DynamicRewardFourLayerLongTests(unittest.TestCase):
    def test_28_virtual_days_covers_four_layers_and_repeated_resets(self):
        raw=fixture()
        before=copy.deepcopy(raw)
        r=evaluate_structural_scenario(raw)
        self.assertEqual(raw,before)
        self.assertEqual(r["reset_counts"],{"rebirth":56,"ascend":11,"transcend":2})
        expected={"ore_layer":Decimal(1),"core_layer":Decimal(43200),
                  "essence_layer":Decimal(216000),"star_layer":Decimal(864000)}
        self.assertEqual(r["first_event_times_by_type"]["layer_unlock"],expected)
        self.assertEqual(r["first_event_times_by_type"]["milestone"]["rebirth_three"],Decimal(129600))
        self.assertEqual(r["checkpoint_snapshots"][-1]["time"],Decimal(2419200))
        self.assertGreater(r["fixed_ticks_avoided"],2400000)
        self.assertLessEqual(r["tick_evaluations"],1200)
        self.assertFalse(r["original_game_parity_verified"])
        self.assertFalse(r["automatic_balance_ready"])

    def test_scaled_four_layer_full_fixed_tick_matches_hybrid(self):
        raw=fixture()
        raw["duration"]="250"
        raw["structure"]["resets"]["rebirth"]["requires"][0]["value"]="20"
        raw["structure"]["resets"]["rebirth"]["reward_formula"]["divisor"]="10"
        raw["checkpoint_times"]=["10","30","50","200","250"]
        raw["max_ticks"]=250
        raw.pop("max_evaluations")
        fixed=evaluate_structural_scenario({**raw,"accelerated":False})
        fast=evaluate_structural_scenario({**raw,"accelerated":True})
        for field in ("event_timeline","final_state","reset_counts","checkpoint_snapshots"):
            self.assertEqual(fixed[field],fast[field],field)
        self.assertEqual(fast["first_event_times_by_type"]["layer_unlock"]["star_layer"],Decimal(200))

    def test_rejects_too_small_hybrid_evaluation_budget(self):
        raw=fixture()
        raw["max_evaluations"]=2
        with self.assertRaisesRegex(ValueError,"budget"):
            evaluate_structural_scenario(raw)
