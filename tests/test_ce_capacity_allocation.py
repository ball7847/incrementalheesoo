import unittest

from balance.ce_capacity_allocation import allocate_ce_automation_capacity

BASE = [f"ce/quantum/{x}" for x in range(51, 58)]


class CeCapacityAllocationTests(unittest.TestCase):
    def test_capacity_not_spent_as_currency(self):
        out = allocate_ce_automation_capacity("15", BASE[:4])
        self.assertEqual(out["capacity_allocated"], "15")
        self.assertEqual(out["capacity_remaining"], "0")
        self.assertEqual(out["allocated_source_ids"], BASE[:3])
        self.assertEqual([e["affordable_under_capacity_only"] for e in out["events"]],
                         [True, True, True, False])
        self.assertIsNone(out["original_qubit_quantity_after_allocation"])
        self.assertFalse(out["original_unlock_and_execution_verified"])

    def test_challenge_cost_doubles_capacity_requirement(self):
        out = allocate_ce_automation_capacity("15", BASE[:3], challenge=3)
        self.assertEqual([e["capacity_requirement"] for e in out["events"]],
                         ["2", "8", "20"])
        self.assertEqual(out["capacity_allocated"], "10")

    def test_invalid_purchase_sequence_and_negative_capacity(self):
        for seq in ([BASE[0], BASE[0]], ["ce/program/5"], None):
            with self.subTest(seq=seq), self.assertRaises(ValueError):
                allocate_ce_automation_capacity("20", seq)
        with self.assertRaises(ValueError):
            allocate_ce_automation_capacity("-1", BASE[:1])
        with self.assertRaises(ValueError):
            allocate_ce_automation_capacity("20", BASE[:1], challenge=True)

    def test_higher_cost_does_not_block_later_affordable_action(self):
        out = allocate_ce_automation_capacity("5", [BASE[2], BASE[0], BASE[1]])
        self.assertEqual(out["allocated_source_ids"], BASE[:2])
        self.assertEqual(out["capacity_allocated"], "5")


if __name__ == "__main__":
    unittest.main()
