import copy
from decimal import Decimal
import unittest

from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.structural_scenario_cli import evaluate_structural_scenario


def scenario():
    return {"economy":{"currencies":{"ore":{"initial":"10"}},"actions":{"miner":{"cost":{"ore":"1"},"max_level":100}}},
            "structure":{"automations":{"auto":{"acquisition":"free_unlock","operation":"purchase_action",
                "target":"miner","interval":"4","speed_upgrade":{"cost":{"ore":"2"},
                    "ratio":"2","factor":"0.5","min_interval":"1","max_level":2}}}},
            "duration":"12","step":"1","speed_upgrade_schedule":[
                {"time":"2","id":"auto"},{"time":"5","id":"auto"}]}


def events(result, kind):
    return [(e["time"],e["id"]) for e in result["event_timeline"] if e["type"]==kind]


class AutomationSpeedTests(unittest.TestCase):
    def run_compare(self, raw):
        before=copy.deepcopy(raw)
        slow=evaluate_structural_scenario(dict(raw,accelerated=False))
        fast=evaluate_structural_scenario(dict(raw,accelerated=True))
        self.assertEqual(raw,before)
        for key in ("final_state","event_timeline","automation_speed_levels",
                    "automation_speed_purchases","automation_speed_attempts"):
            self.assertEqual(slow[key],fast[key],key)
        return fast

    def test_paid_upgrade_reschedules_relative_clock(self):
        result=self.run_compare(scenario())
        self.assertEqual(events(result,"automation_speed_upgrade"),
                         [(Decimal(2),"auto"),(Decimal(5),"auto")])
        self.assertEqual(events(result,"automatic_action"),
                         [(Decimal(t),"auto") for t in (4,6,7,8)])
        self.assertEqual(result["automation_speed_levels"],{"auto":2})
        self.assertEqual(result["automation_speed_attempts"],{"auto":2})
        self.assertEqual(result["final_state"]["balances"]["ore"],Decimal(0))

    def test_tick_phase_recalculates_after_speed_upgrade(self):
        raw=scenario()
        auto=raw["structure"]["automations"]["auto"]
        auto.update(clock="tick_phase",phase_ticks=0)
        raw["speed_upgrade_schedule"]=[{"time":"2","id":"auto"}]
        result=self.run_compare(raw)
        self.assertEqual(events(result,"automatic_action")[:2],[(Decimal(0),"auto"),(Decimal(2),"auto")])
        self.assertEqual(result["automation_speed_levels"]["auto"],1)

    def test_blocked_and_max_levels(self):
        raw=scenario()
        raw["economy"]["currencies"]["ore"]["initial"]="1"
        raw["speed_upgrade_schedule"]=[{"time":"2","id":"auto"}]
        r=self.run_compare(raw)
        self.assertEqual(events(r,"automation_speed_blocked"),[(Decimal(2),"auto")])
        self.assertEqual(r["automation_speed_levels"]["auto"],0)
        raw=scenario()
        raw["speed_upgrade_schedule"].append({"time":"7","id":"auto"})
        r=self.run_compare(raw)
        self.assertEqual(r["automation_speed_attempts"]["auto"],3)
        self.assertEqual(r["automation_speed_purchases"]["auto"],2)

    def test_reset_loses_speed_only_when_automation_not_preserved(self):
        raw=scenario()
        raw["economy"]["currencies"]["core"]={"initial":"0"}
        raw["structure"]["resets"]={"prestige":{"requires":[],"reset_currencies":["ore"],
          "reward_currency":"core","reward_amount":"1","reset_automations":["auto"]}}
        raw["reset_schedule"]=[{"time":"8","id":"prestige"}]
        raw["speed_upgrade_schedule"]=[{"time":"2","id":"auto"}]
        r=self.run_compare(raw)
        self.assertEqual(r["automation_speed_levels"]["auto"],0)
        self.assertEqual(events(r,"automation_granted"),[(Decimal(0),"auto"),(Decimal(8),"auto")])
        self.assertEqual(events(r,"automation_activation"),[(Decimal(0),"auto"),(Decimal(8),"auto")])
        raw["structure"]["resets"]["prestige"]["reset_automations"]=[]
        r=self.run_compare(raw)
        self.assertEqual(r["automation_speed_levels"]["auto"],1)

    def test_invalid_speed_configs_and_schedule(self):
        for update in ({"max_level":0},{"factor":"1"},{"factor":"0"},{"min_interval":"0"},
                       {"ratio":"0.5"},{"cost":{"unknown":"1"}},{"unexpected":1}):
            raw=scenario()
            raw["structure"]["automations"]["auto"]["speed_upgrade"].update(update)
            with self.subTest(update=update),self.assertRaises(ValueError):
                evaluate_structural_scenario(raw)
        for schedule in ([{"time":"2.5","id":"auto"}],[{"time":"2","id":"missing"}],
                         [{"time":"5","id":"auto"},{"time":"2","id":"auto"}]):
            raw=scenario()
            raw["speed_upgrade_schedule"]=schedule
            with self.assertRaises(ValueError):
                evaluate_structural_scenario(raw)

    def test_28_game_days_with_single_upgrade(self):
        raw=scenario()
        raw["duration"]="2419200"
        raw["structure"]["automations"]["auto"]["interval"]="86400"
        raw["structure"]["automations"]["auto"]["speed_upgrade"]["factor"]="0.5"
        raw["structure"]["automations"]["auto"]["speed_upgrade"]["min_interval"]="43200"
        raw["speed_upgrade_schedule"]=[{"time":"43200","id":"auto"}]
        raw["economy"]["actions"]["miner"]["max_level"]=1000
        raw["max_ticks"]=2419201
        raw["max_evaluations"]=250
        raw["accelerated"]=True
        result=evaluate_structural_scenario(raw)
        self.assertEqual(result["automation_speed_levels"]["auto"],1)
        self.assertEqual(result["first_event_times_by_type"]["automatic_action"]["auto"],Decimal(86400))
        self.assertGreater(result["fixed_ticks_avoided"],2400000)
        self.assertLessEqual(result["tick_evaluations"],250)
