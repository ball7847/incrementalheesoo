import copy
import json
from pathlib import Path
import unittest
from balance.structural_dependency_audit import audit_structural_dependencies

PATH = Path(__file__).resolve().parents[1] / "balance/examples/structural-dependency-audit.json"


def fixture():
    return json.loads(PATH.read_text(encoding="utf-8"))


class StructuralDependencyAuditTests(unittest.TestCase):
    def test_cycle_and_downstream_automation_are_blocked(self):
        src = fixture()
        before = copy.deepcopy(src)
        result = audit_structural_dependencies(src)
        self.assertEqual(src, before)
        self.assertEqual(result["cycles"], [[
            "layers/cycle_l", "milestones/cycle_m"]])
        blocked = result["potential_prerequisite_deadlock_nodes"]
        self.assertEqual(blocked, [
            "automations/blocked_auto", "layers/cycle_l", "milestones/cycle_m"])
        nodes = {x["node"]: x for x in result["nodes"]}
        self.assertEqual(nodes["automations/auto"]["structural_dependencies"],
                         ["layers/gate_layer"])
        self.assertFalse(nodes["automations/auto"]["potential_prerequisite_deadlock"])
        self.assertTrue(nodes["automations/blocked_auto"]["potential_prerequisite_deadlock"])
        self.assertFalse(result["original_game_parity_verified"])

    def test_resource_sources_do_not_claim_reachability(self):
        sources = {x["currency"]: x for x in
                   audit_structural_dependencies(fixture())["currencies"]}
        self.assertEqual(sources["ore"]["declared_sources"], ["base_production"])
        self.assertEqual(sources["core"]["declared_sources"], ["action/miner"])
        self.assertEqual(sources["unused"]["declared_sources"], ["resets/rebirth"])
        self.assertFalse(sources["unused"]["economic_attainability_proven"])
        raw = fixture()
        raw["scenario"]["economy"]["currencies"]["isolated"] = {"rate": "0"}
        source = {x["currency"]: x for x in
                  audit_structural_dependencies(raw)["currencies"]}
        self.assertTrue(source["isolated"]["no_declared_positive_source"])

    def test_self_cycle_detected_and_independent_milestone_safe(self):
        raw = fixture()
        raw["scenario"]["structure"]["milestones"]["cycle_m"]["requires"] = [
            {"type": "milestone_achieved", "id": "cycle_m"}]
        result = audit_structural_dependencies(raw)
        self.assertEqual(result["cycles"], [["milestones/cycle_m"]])
        self.assertNotIn("milestones/gate",
                         result["potential_prerequisite_deadlock_nodes"])

    def test_zero_reset_count_is_not_cycle_dependency(self):
        raw = fixture()
        raw["scenario"]["structure"]["resets"]["rebirth"]["requires"] = [
            {"type": "reset_count_at_least", "id": "rebirth", "value": 0}]
        report = audit_structural_dependencies(raw)
        node = next(x for x in report["nodes"] if x["node"]=="resets/rebirth")
        self.assertEqual(node["structural_dependencies"], [])
        self.assertFalse(node["direct_cycle_member"])
        self.assertNotIn("resets/rebirth", report["potential_prerequisite_deadlock_nodes"])
        raw["scenario"]["structure"]["resets"]["rebirth"]["requires"][0]["value"] = 1
        report = audit_structural_dependencies(raw)
        self.assertIn(["resets/rebirth"], report["cycles"])

    def test_duplicate_or_unknown_fields_not_accepted(self):
        for item in ({}, [], {"scenario": {}, "source_parity": True}):
            with self.assertRaises(ValueError):
                audit_structural_dependencies(item)

    def test_pinned_long_example_has_no_synthetic_dependency_cycles(self):
        path = PATH.parent / "four-layer-28day-integrated.json"
        scenario = json.loads(path.read_text(encoding="utf-8"))["scenario"]
        result = audit_structural_dependencies({"scenario": scenario})
        self.assertEqual(result["cycles"], [])
        self.assertEqual(result["potential_prerequisite_deadlock_nodes"], [])
