import unittest
from decimal import Decimal

from balance.credited_rate_recovery import (
    begin_credited_recovery, observe_credited_recovery, end_credited_recovery)
from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle


class CreditedRateRecoveryTests(unittest.TestCase):
    def test_observed_interval_credit_and_censoring(self):
        window=begin_credited_recovery(Decimal(2), "r", 1, "scheduled_reset",
                                       {"ore": Decimal(3)}, ["ore"])
        rate=observe_credited_recovery(window, Decimal(2), Decimal(3),
                                      {"ore":Decimal(1)})
        self.assertEqual(rate["ore"],Decimal(1))
        observe_credited_recovery(window,Decimal(3),Decimal(5),
                                  {"ore":Decimal(6)})
        row=window["currencies"]["ore"]
        self.assertEqual(row["status"],"observed_recovered_by_interval_end")
        self.assertEqual(row["recovered_at_interval_end_game_seconds"],Decimal(5))
        self.assertEqual(row["recovery_duration_upper_bound_game_seconds"],Decimal(3))
        end_credited_recovery(window,Decimal(8),"next_reset")
        with self.assertRaises(ValueError):
            observe_credited_recovery(window,Decimal(8),Decimal(9),{"ore":Decimal(1)})

    def test_no_baseline_and_cap_discard_are_not_fabricated(self):
        window=begin_credited_recovery(Decimal(0),"r",1,"scheduled_reset",
                                       {},["ore"])
        observe_credited_recovery(window,Decimal(0),Decimal(1),{"ore":Decimal(0)})
        self.assertEqual(window["currencies"]["ore"]["status"],
                         "unknown_pre_reset_interval")
        self.assertIsNone(window["currencies"]["ore"][
            "recovered_at_interval_end_game_seconds"])

    def test_runtime_integrates_realized_credits_without_mutating_ledger(self):
        model=build_model({"currencies":{"ore":{"rate":"1","cap":"3"},
                                          "core":{"rate":"0"}}})
        structure=build_structure({"resets":{"r":{
            "requires":[{"type":"currency_at_least","id":"ore","value":"2"}],
            "reset_currencies":["ore"],"reset_actions":[],
            "reward_currency":"core","reward_amount":"1"
        }}},currencies=["ore","core"],actions=[])
        result=run_automation_lifecycle(model,structure,"8","1",
                                       reset_schedule=[{"time":"3","id":"r"}],
                                       accelerated=False)
        windows=result["post_reset_credited_rate_recovery"]
        self.assertEqual(len(windows),1)
        self.assertTrue(windows[0]["interval_average_not_instantaneous"])
        self.assertEqual(windows[0]["currencies"]["ore"][
            "pre_reset_last_interval_credited_rate"],Decimal(1))
        self.assertEqual(windows[0]["currencies"]["ore"][
            "first_post_reset_interval_credited_rate"],Decimal(1))
        self.assertTrue(result["currency_conservation"]["all_balanced"])

if __name__ == "__main__":
    unittest.main()
