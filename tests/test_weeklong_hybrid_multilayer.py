"""Seven synthetic game-days with actual repeated resets and delayed automation."""
from decimal import Decimal
import unittest

from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle

ONE_DAY=Decimal(86400)
STEP=Decimal(10)


def scenario():
    econ=build_model({
        "currencies":{"ore":{"initial":"0","rate":"1"},"core":{"initial":"0","rate":"0"}},
        "actions":{"drill":{"cost":{"ore":"100"},"max_level":1,
                            "production":{"ore":"1"}}},
    })
    structure=build_structure({
        "resets":{"r":{"requires":[{"type":"currency_at_least","id":"ore","value":"1000"}],
            "reset_currencies":["ore"],"reset_actions":["drill"],
            "reward_currency":"core","reward_amount":"1"}},
        "milestones":{"mid":{"requires":[{"type":"reset_count_at_least",
                                      "id":"r","value":"3"}],"effect":"flag_only"}},
        "layers":{"upper":{"requires":[{"type":"milestone_achieved","id":"mid"}],
                           "cost":{"core":"1"}}},
        "automations":{"auto_drill":{"requires":[{"type":"layer_unlocked","id":"upper"}],
                   "acquisition":"free_unlock","operation":"purchase_action",
                   "target":"drill","interval":"3600"}},
    },currencies=["ore","core"],actions=["drill"])
    return econ,structure


def execute(days,accelerated):
    econ,structure=scenario()
    times=[{"time":str(ONE_DAY*n),"id":"r"} for n in range(1,days+1)]
    return run_automation_lifecycle(
        econ,structure,str(ONE_DAY*days),str(STEP),
        reset_schedule=times,auto_purchase=False,auto_activate=True,
        accelerated=accelerated,max_ticks=100000,max_events=5000,
        max_evaluations=100000 if not accelerated else 10000)


class WeeklongHybridMultiLayerTests(unittest.TestCase):
    def test_two_day_fixed_and_hybrid_are_exact(self):
        slow=execute(2,False)
        fast=execute(2,True)
        self.assertEqual(slow["state"],fast["state"])
        self.assertEqual(slow["events"],fast["events"])
        self.assertEqual(slow["currency_ledger"],fast["currency_ledger"])
        self.assertEqual(slow["reset_transition_audits"],fast["reset_transition_audits"])
        self.assertTrue(slow["currency_conservation"]["all_balanced"])
        self.assertGreater(fast["fixed_ticks_avoided"],10000)

    def test_seven_game_days_repeated_resets_milestone_layer_automation(self):
        result=execute(7,True)
        self.assertEqual(result["duration"],Decimal(604800))
        self.assertEqual(result["theoretical_fixed_tick_evaluations"],60481)
        self.assertGreater(result["fixed_ticks_avoided"],50000)
        self.assertEqual(result["reset_counts"]["r"],7)
        self.assertEqual(len(result["reset_transition_audits"]),7)
        self.assertEqual(result["state"]["balances"]["core"],Decimal(6))
        self.assertIn("mid",result["state"]["milestones"])
        self.assertIn("upper",result["state"]["layers"])
        self.assertIn("auto_drill",result["state"]["active_automations"])
        self.assertGreater(result["executed_actions"].get("auto_drill",0),0)
        self.assertTrue(result["currency_conservation"]["all_balanced"])
        self.assertEqual(result["currency_conservation"]["currencies"]["ore"]["difference"],Decimal(0))
        self.assertFalse(result["source_game_parity_verified"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_layer_and_automation_unlock_only_after_third_reset(self):
        result=execute(4,True)
        mid=next(e for e in result["events"] if e["type"]=="milestone")
        layer=next(e for e in result["events"] if e["type"]=="layer_unlock")
        unlocked=next(e for e in result["events"] if e["type"]=="automation_unlock")
        self.assertEqual(mid["time"],ONE_DAY*3)
        self.assertEqual(layer["time"],ONE_DAY*3)
        self.assertEqual(unlocked["time"],ONE_DAY*3)
        self.assertTrue(all(e["time"]>=ONE_DAY*3 for e in result["events"]
                            if e["type"]=="automatic_action"))

if __name__=="__main__":
    unittest.main()
