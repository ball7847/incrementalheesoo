import copy
import unittest

from balance.source_checkpoint_catalog import evaluate_source_checkpoint_catalog


class SourceCheckpointWorkbenchTests(unittest.TestCase):
    def test_catalog_is_verified_without_clock_conversion(self):
        raw = {}
        snapshot = copy.deepcopy(raw)
        result = evaluate_source_checkpoint_catalog(raw)
        self.assertEqual(raw, snapshot)
        self.assertEqual(result["source_game_count"], 6)
        self.assertEqual(result["observation_count"], 22)
        self.assertFalse(result["source_clock_conversion_performed"])
        self.assertFalse(result["automatic_balance_ready"])
        self.assertFalse(result["user_game_changes_applied"])
        ad = [r for r in result["observations"] if r["game"] == "ad"]
        self.assertEqual(len(ad), 3)
        self.assertTrue(all(not row["exact_event_timestamp_known"] for row in ad))

    def test_reject_unrequested_source_override(self):
        for value in ({"source": "custom"}, [], None):
            with self.assertRaises(ValueError):
                evaluate_source_checkpoint_catalog(value)

if __name__ == "__main__":
    unittest.main()
