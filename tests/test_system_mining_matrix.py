"""P1 inventory coverage tests: no original runtime certification."""
import unittest

from balance.system_mining_matrix import build_system_matrix, GAP


class MiningMatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_system_matrix()

    def test_every_game_and_source_record_retained(self):
        self.assertEqual(self.report["game_count"], 6)
        self.assertEqual(self.report["inventory_source_record_count"], 247)
        self.assertEqual(len(self.report["games"]), 6)

    def test_real_inventory_category_counts(self):
        games = {row["game_id"]: row for row in self.report["games"]}
        self.assertEqual(games["ce"]["mechanisms"]["automation"]["source_record_count"], 8)
        self.assertEqual(games["ce"]["mechanisms"]["milestone"]["source_record_count"], 7)
        self.assertEqual(games["tpt"]["mechanisms"]["layer_or_prestige"]["source_record_count"], 1)
        self.assertEqual(games["ad"]["mechanisms"]["layer_or_prestige"]["source_record_count"], 5)
        self.assertEqual(games["shark"]["mechanisms"]["automation"]["inventory_status"], GAP)

    def test_source_provenance_and_noncertification(self):
        for game in self.report["games"]:
            self.assertFalse(game["complete_reset_preservation_matrix_verified"])
            self.assertFalse(game["generic_full_game_execution_verified"])
            for mechanism in game["mechanisms"].values():
                self.assertEqual(mechanism["source_record_count"], len(mechanism["records"]))
                for record in mechanism["records"]:
                    self.assertTrue(record["source_evidence"])
                    self.assertTrue(record["version_id"])
                    self.assertEqual(record["generic_execution_status"],
                                     "not_verified_by_this_matrix")

    def test_missing_record_does_not_imply_absence(self):
        report = self.report
        self.assertIn("not an absent", report["caveat"])


if __name__ == "__main__":
    unittest.main()
