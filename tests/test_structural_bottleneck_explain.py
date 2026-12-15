import copy
import json
from pathlib import Path
import unittest
from balance.structural_bottleneck_explain import explain_structural_bottlenecks

P=Path(__file__).resolve().parents[1]/"balance/examples/structural-bottleneck-explain.json"
def fixture():return json.loads(P.read_text(encoding="utf-8"))

class StructuralBottleneckExplainTests(unittest.TestCase):
    def test_cycle_and_noncycle_have_distinct_diagnostics(self):
        src=fixture()
        original=copy.deepcopy(src)
        report=explain_structural_bottlenecks(src)
        self.assertEqual(src,original)
        rows={x["node"]:x for x in report["nodes"]}
        self.assertEqual(rows["layers/cycle_l"]["diagnosis"],"cyclic_prerequisite_risk")
        self.assertEqual(rows["milestones/cycle_m"]["diagnosis"],"cyclic_prerequisite_risk")
        self.assertEqual(rows["automations/blocked_auto"]["diagnosis"],"cyclic_prerequisite_risk")
        self.assertFalse(rows["layers/cycle_l"]["observed"])
        self.assertTrue(rows["layers/gate_layer"]["observed"])
        self.assertEqual(rows["layers/gate_layer"]["first_observed_game_seconds"],5)
        self.assertFalse(rows["layers/cycle_l"]["source_game_cause_proven"])
        self.assertFalse(report["original_game_parity_verified"])

    def test_nonobserved_reset_without_cycle_not_assigned_causal_reason(self):
        r=explain_structural_bottlenecks(fixture())
        row=next(x for x in r["nodes"] if x["node"]=="resets/rebirth")
        self.assertEqual(row["diagnosis"],"reset_not_observed_by_horizon")
        self.assertFalse(row["economic_cause_proven"])
        self.assertFalse(row["potential_static_cycle_dependency"])

    def test_short_horizon_is_unobserved_not_dead(self):
        raw=fixture()
        raw["scenario"]["duration"]="2"
        raw["scenario"]["checkpoint_times"]=["0","2"]
        report=explain_structural_bottlenecks(raw)
        row=next(x for x in report["nodes"] if x["node"]=="milestones/gate")
        self.assertEqual(row["diagnosis"],"unobserved_within_declared_horizon")
        self.assertFalse(row["potential_static_cycle_dependency"])

    def test_wrong_contract_rejected(self):
        for payload in ({}, [], {"scenario":{},"source_claim":True}):
            with self.assertRaises(ValueError):
                explain_structural_bottlenecks(payload)
