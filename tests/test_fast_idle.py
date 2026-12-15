"""Differential validation against the pre-existing fixed-tick simulator."""
from decimal import Decimal
import unittest

from balance.engine import Policy, run
from balance.fast_idle import run_fast_idle
from balance.model import build_model


class FastIdleTests(unittest.TestCase):
    def _compare(self, raw, duration, step):
        model = build_model(raw)
        policy = Policy(priority=(), mode="idle")
        regular = run(model, policy, duration, step, record_samples=False)
        fast = run_fast_idle(model, policy, duration, step)
        self.assertEqual(regular["milestones"], fast["milestones"])
        self.assertEqual(regular["events"], fast["events"])
        self.assertEqual(regular["levels"], fast["levels"])
        self.assertEqual(regular["samples"][-1]["balances"], fast["balances"])
        self.assertEqual(regular["samples"][-1]["rates"], fast["rates"])
        return fast

    def test_milestones_chain_and_simultaneous(self):
        result = self._compare({
            "currencies": {"ore": {"initial": "0", "rate": "2"},
                           "gem": {"initial": "1", "rate": "0.5"}},
            "milestones": {
                "a": {"currency": "ore", "threshold": "4"},
                "b": {"currency": "ore", "threshold": "4", "requires": ["a"]},
                "c": {"currency": "gem", "threshold": "3"},
                "d": {"currency": "ore", "threshold": "20", "requires": ["b", "c"]},
            }}, "10", "0.5")
        self.assertEqual(result["milestones"]["a"], Decimal("2"))
        self.assertEqual(result["milestones"]["c"], Decimal("4"))
        self.assertEqual(result["milestones"]["d"], Decimal("10"))

    def test_boundary_and_unreachable(self):
        self._compare({"currencies": {"ore": {"initial": "4", "rate": 0}},
                       "milestones": {
                           "at_zero": {"currency": "ore", "threshold": 4},
                           "never": {"currency": "ore", "threshold": 5}}},
                      "50", "0.25")

    def test_parameterized_differential(self):
        for rate in ("0", "0.2", "3"):
            for initial in ("0", "1", "4"):
                for threshold in ("0", "2", "6"):
                    with self.subTest(rate=rate, initial=initial, threshold=threshold):
                        self._compare({"currencies": {"ore": {
                            "initial": initial, "rate": rate}},
                            "milestones": {"m": {
                                "currency": "ore", "threshold": threshold}}},
                            "12", "0.25")

    def test_long_horizon_without_looping_1m_ticks(self):
        model = build_model({"currencies": {"ore": {
            "rate": "1", "initial": "0"}},
            "milestones": {"first": {"currency": "ore", "threshold": "100"}}})
        result = run_fast_idle(model, Policy(priority=(), mode="idle"),
                               "2419200", "0.05")
        self.assertEqual(result["milestones"]["first"], Decimal(100))
        self.assertEqual(result["balances"]["ore"], Decimal("2419200"))
        self.assertGreater(result["fixed_ticks_avoided"], 48000000)

    def test_reject_dynamic_and_unsupported(self):
        models = [
            {"currencies": {"ore": {"rate": 1, "cap": 4}}},
            {"currencies": {"ore": {"rate": 1, "softcap_start": 2,
                                     "softcap_power": "0.5"}}},
            {"currencies": {"ore": {"rate": 1}}, "boost_by_balance": {
                "ore": {"ore": "0.01"}}},
        ]
        for raw in models:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                run_fast_idle(build_model(raw), Policy(priority=(), mode="idle"),
                              "10", "0.1")
        with self.assertRaises(ValueError):
            run_fast_idle(build_model({"currencies": {"ore": {"rate": 1}}}),
                          Policy(priority=("anything",), mode="priority"),
                          "10", "0.1")
        with self.assertRaises(ValueError):
            run_fast_idle(build_model({"currencies": {"ore": {"rate": 1}}}),
                          Policy(priority=(), mode="idle"), "10.1", "2")


if __name__ == "__main__":
    unittest.main()
