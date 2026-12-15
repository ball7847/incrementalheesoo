import unittest
from copy import deepcopy
from decimal import Decimal
from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.reset_production_rate_recovery import (
    begin_rate_recovery, observe_rate_recovery, end_rate_recovery)


def run(manual, resets, accelerated):
    economy=build_model({
        "currencies":{"ore":{"rate":"1"}, "core":{"rate":"0"}},
        "actions":{"drill":{"cost":{"ore":"2"},"max_level":1,
                            "production":{"ore":"2"}}}
    })
    structure=build_structure({"resets":{"r":{
        "requires":[{"type":"currency_at_least","id":"ore","value":"2"}],
        "reset_currencies":["ore"],"reset_actions":["drill"],
        "reward_currency":"core","reward_amount":"1",
    }}},currencies=["ore","core"],actions=["drill"])
    return run_automation_lifecycle(
        economy,structure,"12","1",accelerated=accelerated,
        manual_action_schedule=[{"time":str(t),"id":"drill"} for t in manual],
        reset_schedule=[{"time":str(t),"id":"r"} for t in resets])


class ProductionRateRecoveryTests(unittest.TestCase):
    def test_first_recovery_after_manual_repurchase(self):
        result=run([1,5],[3,8],True)
        self.assertEqual(len(result["post_reset_production_rate_recovery"]),2)
        first=result["post_reset_production_rate_recovery"][0]
        ore=first["currencies"]["ore"]
        self.assertEqual(ore["pre_reset_effective_rate_per_second"],Decimal(3))
        self.assertEqual(ore["first_post_reset_tick_effective_rate_per_second"],Decimal(1))
        self.assertEqual(ore["status"],"observed_recovered")
        self.assertEqual(ore["recovered_at_game_seconds"],Decimal(5))
        self.assertEqual(ore["recovery_duration_game_seconds"],Decimal(2))
        self.assertEqual(first["observation_end_reason"],"next_reset")
        core=first["currencies"]["core"]
        self.assertEqual(core["status"],"no_positive_pre_reset_rate_baseline")
        self.assertIsNone(core["recovery_duration_game_seconds"])
        self.assertTrue(result["currency_conservation"]["all_balanced"])

    def test_censoring_at_next_reset_and_horizon(self):
        result=run([1],[3,8],True)
        first,second=result["post_reset_production_rate_recovery"]
        self.assertEqual(first["currencies"]["ore"]["status"],"censored_by_next_reset")
        self.assertEqual(first["observation_end_game_seconds"],Decimal(8))
        self.assertEqual(second["observation_end_reason"],"simulation_horizon")
        self.assertEqual(second["currencies"]["ore"]["status"],"observed_recovered")
        self.assertEqual(second["currencies"]["ore"]["recovery_duration_game_seconds"],Decimal(0))

    def test_fixed_tick_and_hybrid_recoveries_are_identical(self):
        a=run([1,5],[3,8],True)
        b=run([1,5],[3,8],False)
        self.assertEqual(a["post_reset_production_rate_recovery"],
                         b["post_reset_production_rate_recovery"])
        self.assertEqual(a["events"],b["events"])
        self.assertEqual(a["currency_ledger"],b["currency_ledger"])

    def test_bad_windows_reject_cross_clock_or_double_close(self):
        economy=build_model({"currencies":{"ore":{"rate":"1"}}})
        structure=build_structure({},currencies=["ore"],actions=[])
        from balance.structural_lifecycle import new_structure_state
        state=new_structure_state(balances={"ore":Decimal(0)},action_levels={})
        window=begin_rate_recovery(economy,structure,state,Decimal(3),"r",1,"scheduled_reset")
        with self.assertRaisesRegex(ValueError,"precedes"):
            observe_rate_recovery(window,Decimal(2),{"ore":Decimal(1)})
        observe_rate_recovery(window,Decimal(3),{"ore":Decimal(1)})
        end_rate_recovery(window,Decimal(12),"simulation_horizon")
        with self.assertRaisesRegex(ValueError,"duplicate"):
            end_rate_recovery(window,Decimal(12),"simulation_horizon")
        with self.assertRaisesRegex(ValueError,"after"):
            observe_rate_recovery(window,Decimal(13),{"ore":Decimal(1)})

if __name__=="__main__":
    unittest.main()
