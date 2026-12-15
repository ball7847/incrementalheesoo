from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.structural_scenario_cli import evaluate_structural_scenario
from balance.structural_lifecycle import build_structure, apply_structure_event, new_structure_state

EXAMPLE=Path(__file__).resolve().parents[1]/"balance/examples/structural-dynamic-reset-rewards.json"

def fixture():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))

class DynamicResetRewardTests(unittest.TestCase):
    def test_pre_reset_currency_power_reward_and_layer_timing(self):
        raw=fixture()
        original=deepcopy(raw)
        fixed=evaluate_structural_scenario({**raw,"accelerated":False})
        fast=evaluate_structural_scenario({**raw,"accelerated":True})
        self.assertEqual(raw,original)
        self.assertEqual(fixed["event_timeline"],fast["event_timeline"])
        self.assertEqual(fixed["final_state"],fast["final_state"])
        self.assertEqual(fast["reset_counts"],{"rebirth":2})
        self.assertEqual(fast["final_state"]["balances"]["core"],Decimal(8))
        self.assertEqual(fast["first_event_times_by_type"]["layer_unlock"]["core_layer"],Decimal(5))
        self.assertEqual(fast["first_event_times_by_type"]["milestone"]["core_eight"],Decimal(10))
        self.assertEqual([x["time"] for x in fast["event_timeline"]
                          if x["type"]=="automatic_reset"],[Decimal(5),Decimal(10)])

    def test_floor_minimum_is_explicit(self):
        raw=fixture()
        raw["structure"]["resets"]["rebirth"]["requires"][0]["value"]="1"
        raw["structure"]["resets"]["rebirth"]["reward_formula"]["divisor"]="100"
        raw["duration"]="1"
        raw["automatic_reset_policy"][0]["max_executions"]=1
        r=evaluate_structural_scenario(raw)
        self.assertEqual(r["final_state"]["balances"]["core"],Decimal(1))

    def test_curve_preview_does_not_mutate_pre_state(self):
        spec=fixture()
        s=build_structure(spec["structure"],currencies=["ore","core"],actions=[])
        start=new_structure_state(balances={"ore":"15","core":"1"},action_levels={})
        end=apply_structure_event(s,start,"resets","rebirth")
        self.assertEqual(start["balances"]["ore"],Decimal(15))
        self.assertEqual(end["balances"]["ore"],Decimal(0))
        self.assertEqual(end["balances"]["core"],Decimal(10))

    def test_exclusive_schema_and_source_validation(self):
        edits=[{"reward_amount":"1"},{"reward_formula":{ "type":"floor_scaled_power",
                "source_currency":"core","divisor":"5","power":2,"minimum":"1"}}]
        for update in edits:
            raw=fixture()
            raw["structure"]["resets"]["rebirth"].update(update)
            with self.assertRaises(ValueError):
                evaluate_structural_scenario(raw)
        for key,value in (("power",True),("power",5),("divisor","0"),
                          ("minimum","0.5")):
            raw=fixture()
            raw["structure"]["resets"]["rebirth"]["reward_formula"][key]=value
            with self.assertRaises(ValueError):
                evaluate_structural_scenario(raw)

    def test_legacy_flat_reward_unmodified(self):
        raw=fixture()
        reset=raw["structure"]["resets"]["rebirth"]
        reset.pop("reward_formula")
        reset["reward_amount"]="3"
        report=evaluate_structural_scenario(raw)
        self.assertEqual(report["final_state"]["balances"]["core"],Decimal(6))
