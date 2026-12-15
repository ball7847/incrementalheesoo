import unittest
from decimal import Decimal

from balance.shark_clock_parity_counterexample import (
    source_vs_generic_automation_clock_witness,
)


class NativeSourceClockCounterexampleTests(unittest.TestCase):
    def test_equal_dt_but_different_auto_trigger_count(self):
        result = source_vs_generic_automation_clock_witness()
        self.assertEqual(result["one_source_calc_call"]["trigger_count"], 1)
        self.assertEqual(result["five_source_calc_calls"]["trigger_count"], 2)
        self.assertEqual(
            result["generic_hypothetical_purchase_action"]["execution_count"], 2)
        self.assertEqual(
            result["generic_hypothetical_purchase_action"]["first_event_times"],
            [Decimal("1"), Decimal("2")])
        self.assertFalse(result["same_clock_behavior_under_all_time_sampling"])
        self.assertFalse(result["generic_automation_full_source_parity_verified"])
        self.assertFalse(result["automatic_balance_ready"])
        self.assertEqual(result["source_commit"],
                         "7c4003568bc62e070cb35e612674efce9ee2ef90")


if __name__ == "__main__":
    unittest.main()
