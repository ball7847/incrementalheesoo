import unittest

from tools.inventory_lineage import summarize


class InventoryLineageTest(unittest.TestCase):
    def test_exact_id_matching_is_not_completion(self):
        inventory = {"candidates": [
            {"id": "g/a", "kind": "upgrade"},
            {"id": "g/b", "kind": "prestige"},
        ]}
        records = [{"id": "g/a", "kind": "upgrade"}]
        actual = summarize(inventory, records)
        self.assertEqual(actual["exact_id_matches"], 1)
        self.assertEqual(actual["candidate_ids_without_exact_record_match"], 1)
        self.assertIsNone(actual["content_completion_rate"])
        self.assertFalse(actual["full_population_known"])

    def test_disjoint_namespaces_do_not_count_as_completed(self):
        inventory = {"candidates": [{"id": "g/inventory/a", "kind": "upgrade"}]}
        records = [{"id": "g/formula/a", "kind": "formula"}]
        actual = summarize(inventory, records)
        self.assertEqual(actual["exact_id_matches"], 0)
        self.assertEqual(actual["record_ids_without_exact_candidate_match"], 1)
        self.assertIsNone(actual["content_completion_rate"])

    def test_duplicates_are_reported_without_inflating_id_matches(self):
        inventory = {"candidates": [{"id": "g/a", "kind": "upgrade"},
                                    {"id": "g/a", "kind": "upgrade"}]}
        records = [{"id": "g/a", "kind": "upgrade"}]
        actual = summarize(inventory, records)
        self.assertEqual(actual["identified_candidates"], 2)
        self.assertEqual(actual["duplicate_candidate_ids"], 1)
        self.assertEqual(actual["exact_id_matches"], 1)


if __name__ == "__main__":
    unittest.main()
