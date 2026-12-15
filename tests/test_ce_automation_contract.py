import unittest

from balance.ce_automation_contract import ce_automation_contract


class CeAutomationContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = ce_automation_contract()

    def test_seven_capacity_automations_and_one_program(self):
        self.assertEqual(self.catalog["source_record_count"], 8)
        records = self.catalog["quantum_automation_unlocks"]
        self.assertEqual([v["upgrade_id"] for v in records],
                         ["51", "52", "53", "54", "55", "56", "57"])
        self.assertEqual([v["base_capacity_requirement"] for v in records],
                         ["1", "4", "10", "17", "26", "86", "4000"])

    def test_explicit_non_spending_contract(self):
        for item in self.catalog["quantum_automation_unlocks"]:
            self.assertFalse(item["supported_by_generic_spend_currency_automation"])
            self.assertIsNone(item["activation_schedule"])
            self.assertTrue(item["source_evidence"])
            self.assertEqual(item["challenge_cost_modifier_recorded"]["challenges"], [3, 7])
        self.assertTrue(self.catalog["generic_mapping_blocked"])

    def test_program_activation_condition_without_fabricated_schedule(self):
        program = self.catalog["program_automation"]
        self.assertEqual(program["recorded_activation_condition"], "shopBought[3] ≥1")
        self.assertIsNone(program["tick_frequency_seconds"])
        self.assertFalse(program["generic_runtime_equivalence_verified"])


if __name__ == "__main__":
    unittest.main()
