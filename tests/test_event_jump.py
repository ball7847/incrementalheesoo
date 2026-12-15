"""Only synthetic constant-rate segments: NOT original game certification."""
import unittest
from decimal import Decimal

from balance.event_jump import jump_to_next_event


class LinearEventJumpTests(unittest.TestCase):
    def test_exact_fractional_boundary(self):
        result = jump_to_next_event({"gold": "0"}, {"gold": "0.3"},
                                    {"buy": {"gold": "1"}}, "0.1")
        self.assertEqual(result["ticks"], 34)
        self.assertEqual(result["balances"]["gold"], "1.02")
        self.assertEqual(result["ready_events"], ["buy"])

    def test_multiple_currencies_and_tie(self):
        result = jump_to_next_event(
            {"a": "1", "b": "0"}, {"a": "2", "b": "1"},
            {"upgrade": {"a": "5", "b": "2"}, "unlock": {"a": "5"}},
            "1",
        )
        self.assertEqual(result["ticks"], 2)
        self.assertEqual(result["ready_events"], ["unlock", "upgrade"])

    def test_ready_at_zero(self):
        result = jump_to_next_event({"a": 10}, {"a": 0},
                                    {"unlocked": {"a": 5}}, 1, max_ticks=100)
        self.assertEqual(result["ticks"], 0)
        self.assertEqual(result["ready_events"], ["unlocked"])

    def test_cap_and_stalled_are_unreachable(self):
        result = jump_to_next_event({"a": 2}, {"a": 1},
                                    {"blocked": {"a": 5}}, 1, caps={"a": 4})
        self.assertEqual(result["status"], "unreachable")
        self.assertIsNone(result["ticks"])
        result = jump_to_next_event({"a": 2}, {"a": 0},
                                    {"blocked": {"a": 5}}, 1)
        self.assertEqual(result["status"], "unreachable")

    def test_horizon_no_event(self):
        result = jump_to_next_event({"a": 2}, {"a": 3},
                                    {"later": {"a": 50}}, 1, max_ticks=5)
        self.assertEqual(result["ticks"], 5)
        self.assertEqual(result["status"], "horizon")
        self.assertEqual(result["balances"]["a"], "17")

    def test_cap_limited_state(self):
        result = jump_to_next_event({"a": 1, "b": 0}, {"a": 3, "b": 1},
                                    {"buy": {"b": 5}}, 1, caps={"a": 4})
        self.assertEqual(result["balances"], {"a": "4", "b": "5"})

    def test_strict_inputs(self):
        arguments = ({"a": 0}, {"a": 1}, {"buy": {"a": 2}}, 1)
        for step in (0, -1, 0.1, "NaN", "Infinity", True):
            with self.subTest(step=step), self.assertRaises(ValueError):
                jump_to_next_event(*arguments[:3], step)
        with self.assertRaises(ValueError):
            jump_to_next_event({"a": 0}, {"a": -1}, arguments[2], 1)
        with self.assertRaises(ValueError):
            jump_to_next_event(*arguments, max_ticks=-1)
        with self.assertRaises(ValueError):
            jump_to_next_event(*arguments, max_ticks=True)
        with self.assertRaises(ValueError):
            jump_to_next_event({"a": 0}, {"a": 1}, {"bad": {"b": 2}}, 1)

    def test_differential_against_discrete_tick_baseline(self):
        # 29 bounded fixed-step scenarios, including a zero-tick goal.
        for start in range(3):
            for rate in range(1, 4):
                for target in range(0, 10):
                    result = jump_to_next_event(
                        {"a": str(start)}, {"a": str(rate)},
                        {"event": {"a": str(target)}}, "0.25", max_ticks=200)
                    balance = Decimal(start)
                    expected = 0
                    while balance < Decimal(target) and expected < 200:
                        balance += Decimal(rate) * Decimal("0.25")
                        expected += 1
                    self.assertEqual(result["ticks"], expected)
                    self.assertEqual(Decimal(result["balances"]["a"]), balance)


if __name__ == "__main__":
    unittest.main()
