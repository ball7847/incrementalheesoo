import unittest
from decimal import Decimal
from balance.structural_lifecycle import build_structure, new_structure_state
from balance.reset_sequence import apply_explicit_reset_sequence


class ExplicitResetSequenceTests(unittest.TestCase):
    def setUp(self):
        self.model = build_structure({
            "resets": {
                "lower": {"reward_currency": "core", "reward_amount": 1,
                          "reset_currencies": ["ore"], "reset_actions": [],
                          "preserve_if": {"ore": [{
                              "type": "reset_count_at_least", "id": "upper", "value": 1
                          }]}},
                "upper": {"reward_currency": "gem", "reward_amount": 1,
                          "reset_currencies": ["core"], "reset_actions": []},
            },
        }, currencies=["ore", "core", "gem"], actions=[])
        self.state = new_structure_state(
            balances={"ore": 10, "core": 0, "gem": 0}, action_levels={})

    def test_order_changes_result_without_mutating_input(self):
        a = apply_explicit_reset_sequence(self.model, self.state, ["lower", "upper"])
        b = apply_explicit_reset_sequence(self.model, self.state, ["upper", "lower"])
        self.assertEqual(a["state"]["balances"],
                         {"ore": Decimal(0), "core": Decimal(0), "gem": Decimal(1)})
        self.assertEqual(b["state"]["balances"],
                         {"ore": Decimal(10), "core": Decimal(1), "gem": Decimal(1)})
        self.assertEqual(self.state["balances"]["ore"], 10)
        self.assertEqual(a["reset_events"][0]["reset_id"], "lower")
        self.assertFalse(a["source_game_order_verified"])

    def test_invalid_cascade_rejected(self):
        with self.assertRaises(ValueError):
            apply_explicit_reset_sequence(self.model, self.state, ["lower", "unknown"])
        with self.assertRaises(ValueError):
            apply_explicit_reset_sequence(self.model, self.state, ["upper", "upper"])
        with self.assertRaises(ValueError):
            apply_explicit_reset_sequence(self.model, self.state, [])
        self.assertEqual(self.state["balances"]["core"], Decimal(0))


if __name__ == "__main__":
    unittest.main()
