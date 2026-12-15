import unittest

from balance.tpt_reset_field_deltas import audit_tpt_reset_field_deltas


class TptObservedResetFieldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit_tpt_reset_field_deltas()

    def test_complete_24_by_8_observation_matrix(self):
        self.assertEqual(self.report["integrated_scenario_count"], 24)
        self.assertEqual(self.report["observed_layer_count"], 8)
        self.assertEqual(self.report["layer_state_pairs"], 192)
        self.assertEqual(self.report["field_comparisons"], 2496)
        self.assertEqual(len(self.report["per_field_aggregate"]), 104)
        self.assertFalse(self.report["all_28_layer_retention_verified"])

    def test_original_recorded_player_field_changes(self):
        fields = {(item["layer"], item["field"]): item
                  for item in self.report["per_field_aggregate"]}
        self.assertEqual(sum(item["observed_changes"] for item in fields.values()
                             if item["field"] == "activeChallenge"), 192)
        self.assertEqual(sum(item["observed_changes"] for item in fields.values()
                             if item["field"] == "points"), 162)
        self.assertEqual(sum(item["observed_changes"] for item in fields.values()
                             if item["field"] == "spentOnBuyables"), 162)
        self.assertFalse(self.report["generic_engine_reset_parity_verified"])

    def test_every_comparison_has_original_source_line(self):
        for scenario in self.report["per_scenario_changes"]:
            self.assertEqual(len(scenario["observed_layer_changes"]), 8)
            for row in scenario["observed_layer_changes"].values():
                self.assertGreater(row["source_doReset_line"], 0)
                self.assertEqual(len(row["changed_fields"]) +
                                 len(row["unchanged_fields"]), 13)


if __name__ == "__main__":
    unittest.main()
