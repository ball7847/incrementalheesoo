from collections import Counter
import unittest

from balance.source_automation_compatibility_matrix import audit_automation_rule_compatibility


class AutomationCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=audit_automation_rule_compatibility({})

    def test_three_provenance_scopes_six_game_gaps(self):
        r=self.report
        self.assertEqual(r["source_rule_count"],33)
        self.assertEqual(r["source_catalog_game_count"],3)
        self.assertEqual(r["compared_game_count"],6)
        self.assertEqual(r["primitive_classification_counts"],{
            "interval_clock_primitive_only":23,
            "tick_phase_without_verified_generic_step":7,
            "unsupported_deployment_conflict_and_wall_delta":3,
        })
        self.assertEqual({row["game"]:row["catalogued_rule_count"] for row in r["per_game"]},
                         {"shark":23,"ce":7,"dd":3,"ad":0,"imr":0,"tpt":0})
        self.assertEqual(r["complete_generic_rule_mappings_verified"],0)
        self.assertFalse(r["first_native_execution_times_known"])
        self.assertFalse(r["source_game_clock_conversion_performed"])

    def test_never_converts_tick_phase_into_unknown_seconds(self):
        for row in self.report["rows"]:
            self.assertEqual(len(row["source_blob_sha"]),40)
            self.assertTrue(row["source_file"].startswith("games/"+row["game"]+"/"))
            self.assertFalse(row["complete_rule_representable_without_new_evidence"])
            self.assertIsNone(row["native_first_execution_game_seconds"])
            self.assertFalse(row["original_deployed_behavior_verified"])
            if row["game"]=="ce":
                self.assertEqual(row["generic_trigger_clock_primitive"],"tick_phase")
                self.assertIsNone(row["source_interval_seconds"])
                self.assertIsNotNone(row["source_period_ticks"])
                self.assertIsNotNone(row["source_phase_ticks"])
            elif row["game"]=="dd":
                self.assertIsNone(row["generic_trigger_clock_primitive"])
                self.assertIsNone(row["source_interval_seconds"])
                self.assertIn("wall-delta",row["missing_requirement"])
            else:
                self.assertEqual(row["generic_trigger_clock_primitive"],"activation_interval")
                self.assertIsNotNone(row["source_interval_seconds"])

    def test_empty_request_only_and_no_source_parity(self):
        for value in ([],{"source":"ce"},{"map_clock_to_seconds":0.033}):
            with self.assertRaises(ValueError):
                audit_automation_rule_compatibility(value)
        self.assertFalse(self.report["original_full_game_parity_verified"])
        self.assertFalse(self.report["automatic_balance_ready"])
        self.assertFalse(self.report["user_game_changes_applied"])


if __name__=="__main__":
    unittest.main()
