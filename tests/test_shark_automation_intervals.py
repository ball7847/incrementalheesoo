import unittest

from balance.shark_automation_intervals import shark_original_automation_intervals


class SharkAutomationIntervalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = shark_original_automation_intervals()

    def test_twenty_three_source_automations_across_nine_cost_currencies(self):
        self.assertEqual(self.report["automation_count"], 23)
        self.assertEqual(self.report["fps"], 30)
        self.assertEqual(len(self.report["first_cost_currency_counts"]), 9)
        self.assertEqual(sum(self.report["first_cost_currency_counts"].values()), 23)
        self.assertEqual(self.report["actual_first_unlock_times_verified"], 0)

    def test_original_source_cost_and_minimum_interval_samples(self):
        rows = {item["automation_id"]: item for item in self.report["automations"]}
        self.assertEqual(rows["shark"]["source_cost_currency"], "prestige")
        self.assertEqual(rows["shark"]["source_first_cost"], "1000")
        self.assertEqual(rows["shark"]["source_max_level"], 33)
        self.assertEqual(rows["core_reactor"]["source_max_level"], 55)
        self.assertEqual(rows["core_reactor"]["observed_first_level_interval_seconds"], 9)
        for entry in self.report["automations"]:
            self.assertFalse(entry["source_default_unlocked"])
            self.assertIsNone(entry["first_unlock_seconds"])
            self.assertIsNone(entry["first_activation_seconds"])
            self.assertFalse(entry["generic_engine_runtime_parity_verified"])

    def test_all_original_max_cap_intervals_near_one_thirtieth(self):
        for entry in self.report["automations"]:
            self.assertAlmostEqual(
                entry["observed_minimum_interval_seconds"], 1 / 30, places=12)


if __name__ == "__main__":
    unittest.main()
