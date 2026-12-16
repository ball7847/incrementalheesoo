import unittest
from decimal import Decimal

from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import (
    run_automation_lifecycle, MAX_ACCELERATED_HORIZON_TICKS)


def simple(rate="1", **extra):
    economy=build_model({"currencies":{"ore":{"rate":rate, **extra}}})
    structure=build_structure({},currencies=["ore"],actions=[])
    return economy,structure


class AcceleratedHorizonBudgetTests(unittest.TestCase):
    def test_28_days_at_one_second_without_dense_tick_budget(self):
        economy,structure=simple()
        duration=Decimal(28*24*60*60)
        result=run_automation_lifecycle(
            economy,structure,duration,Decimal(1),
            accelerated=True,max_ticks=100,max_evaluations=50)
        self.assertEqual(result["state"]["balances"]["ore"],duration)
        self.assertEqual(result["theoretical_fixed_tick_evaluations"],int(duration)+1)
        self.assertLessEqual(result["tick_evaluations"],50)
        self.assertTrue(result["currency_conservation"]["all_balanced"])
        self.assertGreater(result["fixed_ticks_avoided"],100)

    def test_same_horizon_rejected_in_dense_mode(self):
        economy,structure=simple()
        with self.assertRaisesRegex(ValueError,"Fixed-tick resource budget"):
            run_automation_lifecycle(economy,structure,"2419200","1",
                                     accelerated=False,max_ticks=100)

    def test_fallback_cannot_evade_evaluation_budget(self):
        economy,structure=simple(rate="4",softcap_start="1",softcap_power="0.5")
        with self.assertRaisesRegex(ValueError,"Evaluation resource budget"):
            run_automation_lifecycle(economy,structure,"1000","1",
                                     accelerated=True,max_ticks=10,max_evaluations=5)

    def test_separate_clock_horizon_limit(self):
        economy,structure=simple()
        with self.assertRaisesRegex(ValueError,"game-clock horizon budget"):
            run_automation_lifecycle(economy,structure,
                                     str(MAX_ACCELERATED_HORIZON_TICKS+1),"1",
                                     accelerated=True,max_ticks=1,max_evaluations=5)

if __name__=="__main__":
    unittest.main()
