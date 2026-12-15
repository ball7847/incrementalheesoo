import unittest
from balance.tpt_layer_visibility import audit_tpt_layer_visibility


class TptLayerVisibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit_tpt_layer_visibility()

    def test_complete_original_31_by_17_visibility_matrix(self):
        self.assertEqual(self.result["selector_count"], 31)
        self.assertEqual(self.result["injected_state_count"], 17)
        self.assertEqual(self.result["original_boolean_observation_count"], 527)
        self.assertEqual(len(self.result["layers"]), 31)
        self.assertEqual(len(self.result["cases"]), 17)
        self.assertFalse(self.result["whole_game_source_parity_certified"])

    def test_fresh_and_first_prestige_visible_source_layers(self):
        cases = {case["injected_state"]: case for case in self.result["cases"]}
        self.assertIn("p", cases["fresh"]["visible_layer_ids"])
        self.assertNotIn("b", cases["fresh"]["visible_layer_ids"])
        self.assertIn("b", cases["p_only"]["visible_layer_ids"])
        self.assertIn("g", cases["p_only"]["visible_layer_ids"])
        self.assertIsNone(cases["p_only"]["source_gameplay_reachable"])

    def test_presence_is_not_gameplay_unlock(self):
        for row in self.result["layers"]:
            self.assertIsNone(row["expected_unlock_seconds"])
            self.assertFalse(row["gameplay_unlock_or_prestige_eligibility_verified"])
            self.assertGreater(row["original_source"]["line"], 0)
            self.assertEqual(
                row["visible_in_injected_cases"] +
                row["not_visible_in_injected_cases"], 17)


if __name__ == "__main__":
    unittest.main()
