import copy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.structural_scenario_cli import evaluate_structural_scenario


def fixture():
    return json.loads((Path(__file__).resolve().parents[1] /
                       "balance/examples/automatic-reset-policy.json").read_text(encoding="utf-8"))


def reset_times(report, kind="automatic_reset"):
    return [(e["id"], e["time"]) for e in report["event_timeline"] if e["type"] == kind]


class AutomaticResetPolicyTests(unittest.TestCase):
    def compare(self, spec):
        fixed = evaluate_structural_scenario(dict(spec, accelerated=False))
        fast = evaluate_structural_scenario(dict(spec, accelerated=True))
        for key in ("event_timeline", "final_state", "reset_counts", "automatic_reset_counts",
                    "automatic_reset_count", "scheduled_reset_count", "first_event_times_by_type"):
            self.assertEqual(fixed[key], fast[key], key)
        return fast

    def test_state_gate_repeated_resets_and_max_count(self):
        r = self.compare(fixture())
        self.assertEqual(reset_times(r), [("rebirth", Decimal(t)) for t in (10,20,30)])
        self.assertEqual(r["automatic_reset_count"],3)
        self.assertEqual(r["automatic_reset_counts"], {"rebirth":3})
        self.assertEqual(r["scheduled_reset_count"],0)
        self.assertEqual(r["final_state"]["balances"], {"ore":Decimal(5),"core":Decimal(3)})
        self.assertFalse(r["automatic_balance_ready"])

    def test_cooldown_and_explicit_reset_precedence(self):
        s = fixture()
        s["duration"] = "20"
        s["structure"]["resets"]["rebirth"]["requires"][0]["value"] = "1"
        s["automatic_reset_policy"][0].update(earliest_time="5", min_interval="5")
        s["reset_schedule"] = [{"id":"rebirth","time":"5"}]
        r = self.compare(s)
        self.assertEqual(reset_times(r,"scheduled_reset"), [("rebirth",Decimal(5))])
        self.assertEqual(reset_times(r), [("rebirth",Decimal(t)) for t in (10,15,20)])
        self.assertEqual(r["reset_counts"], {"rebirth":4})

    def test_two_layer_ordered_resets_and_rewards(self):
        s = fixture()
        s["duration"] = "8"
        s["economy"]["currencies"]["essence"] = {"rate":"0"}
        s["structure"]["resets"]["rebirth"]["requires"][0]["value"] = "4"
        s["structure"]["resets"]["ascend"] = {
            "requires":[{"type":"currency_at_least","id":"core","value":"2"}],
            "reset_currencies":["core"],"reward_currency":"essence","reward_amount":"2"}
        s["automatic_reset_policy"].append(
            {"id":"ascend","earliest_time":"0","min_interval":"1","max_executions":1})
        r = self.compare(s)
        self.assertEqual(reset_times(r), [("rebirth",Decimal(4)),("rebirth",Decimal(8)),("ascend",Decimal(8))])
        self.assertEqual(r["final_state"]["balances"]["essence"], Decimal(2))
        self.assertEqual(r["final_state"]["balances"]["core"], Decimal(0))

    def test_late_purchase_triggers_next_tick_milestone_and_reset(self):
        s = fixture()
        s["duration"] = "15"
        s["economy"]["actions"] = {"miner":{"cost":{"ore":"1"},"max_level":1,"production":{}}}
        s["structure"]["automations"] = {"auto":{"requires":[],"cost":{"ore":"1"},
             "operation":"purchase_action","target":"miner","interval":"10"}}
        s["structure"]["milestones"] = {"trained":{"requires":[
            {"type":"action_level_at_least","id":"miner","value":"1"}],"effect":"flag_only"}}
        s["structure"]["resets"]["rebirth"]["requires"] = [{"type":"milestone_achieved","id":"trained"}]
        s["automatic_reset_policy"][0]["max_executions"] = 1
        r = self.compare(s)
        self.assertEqual(r["first_event_times_by_type"]["automatic_action"]["auto"], Decimal(11))
        self.assertEqual(r["first_event_times_by_type"]["milestone"]["trained"], Decimal(12))
        self.assertEqual(reset_times(r), [("rebirth",Decimal(12))])
        self.assertGreater(r["late_state_recheck_ticks"],0)

    def test_purchased_automation_can_reunlock_before_next_due(self):
        s = fixture()
        s["duration"] = "20"
        s["automatic_reset_policy"] = []
        s["structure"]["resets"] = {}
        s["economy"]["actions"] = {"miner":{"cost":{"ore":"1"},"production":{}}}
        s["structure"]["automations"] = {"auto":{"requires":[
            {"type":"currency_at_least","id":"ore","value":"5"}],"cost":{"ore":"5"},
            "target":"miner","operation":"purchase_action","interval":"20"}}
        r = self.compare(s)
        self.assertEqual([e["time"] for e in r["event_timeline"]
                          if e["type"]=="automation_unlock"], [Decimal(5),Decimal(10)])

    def test_28_virtual_days_with_daily_condition_resets(self):
        s = fixture()
        s["duration"] = "2419200"
        s["structure"]["resets"]["rebirth"]["requires"][0]["value"] = "86400"
        s["automatic_reset_policy"][0]["max_executions"] = 28
        s["max_ticks"] = 2500000
        s["max_evaluations"] = 500
        r = evaluate_structural_scenario(s)
        self.assertEqual(r["automatic_reset_count"],28)
        self.assertEqual(reset_times(r)[-1], ("rebirth",Decimal(2419200)))
        self.assertLessEqual(r["tick_evaluations"],500)
        self.assertGreater(r["fixed_ticks_avoided"],2400000)
        self.assertEqual(r["final_state"]["balances"]["core"],Decimal(28))
        self.assertFalse(r["real_time_or_manual_input_time_observed"])

    def test_inactive_gate_and_future_earliest_censored(self):
        s = fixture()
        s["automatic_reset_policy"][0]["earliest_time"] = "1000"
        r = self.compare(s)
        self.assertEqual(r["automatic_reset_count"],0)
        self.assertNotIn("automatic_reset",r["first_event_times_by_type"])

    def test_invalid_rules_fail_closed(self):
        changes = [{"min_interval":"0"},{"min_interval":"0.5"},{"earliest_time":"0.1"},
                   {"max_executions":0},{"max_executions":10001},{"id":"missing"},
                   {"invented_policy":True}]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ValueError):
                s = fixture()
                s["automatic_reset_policy"][0].update(change)
                evaluate_structural_scenario(s)
        s = fixture()
        s["automatic_reset_policy"].append(copy.deepcopy(s["automatic_reset_policy"][0]))
        with self.assertRaises(ValueError):
            evaluate_structural_scenario(s)


if __name__ == "__main__":
    unittest.main()
