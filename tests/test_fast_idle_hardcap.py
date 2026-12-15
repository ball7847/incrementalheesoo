"""Hardcap boundaries are part of the exact fixed-tick differential trace."""
import unittest
from decimal import Decimal

from balance.engine import Policy, run
from balance.fast_idle import run_fast_idle
from balance.model import build_model


class FastIdleHardcapTests(unittest.TestCase):
    def check(self, config, duration="10", step="0.5"):
        model = build_model(config)
        policy = Policy(priority=(), mode="idle")
        slow = run(model, policy, duration, step, record_samples=False)
        fast = run_fast_idle(model, policy, duration, step)
        self.assertEqual(fast["milestones"], slow["milestones"])
        self.assertEqual(fast["events"], slow["events"])
        self.assertEqual(fast["balances"], slow["samples"][-1]["balances"])
        self.assertEqual(fast["rates"], slow["samples"][-1]["rates"])
        self.assertEqual(fast["diagnostics"], slow["diagnostics"])
        return fast

    def test_simultaneous_milestone_and_hardcap_order(self):
        result = self.check({
            "currencies": {"ore": {"rate": "2", "cap": "7"}},
            "milestones": {"at_cap": {"currency": "ore", "threshold": "7"}},
        })
        self.assertEqual(result["events"], [
            {"time": Decimal("3.5"), "type": "milestone", "id": "at_cap"},
            {"time": Decimal("3.5"), "type": "hardcap", "id": "ore"},
        ])
        self.assertEqual(result["balances"]["ore"], Decimal("7"))

    def test_cap_is_unreachable_gate(self):
        result = self.check({
            "currencies": {"ore": {"rate": "1.5", "cap": "5"}},
            "milestones": {"impossible": {"currency": "ore", "threshold": "6"}},
        })
        self.assertEqual(result["diagnostics"],
                         [{"id": "impossible", "type": "cap_below_threshold"}])
        self.assertEqual([event["type"] for event in result["events"]], ["hardcap"])

    def test_already_capped_at_zero_and_nonproducing_currency(self):
        result = self.check({
            "currencies": {
                "ore": {"initial": "4", "cap": "4", "rate": "0"},
                "gem": {"initial": "0", "rate": "1", "cap": "2"},
            },
        })
        self.assertEqual(result["events"][0],
                         {"time": Decimal(0), "type": "hardcap", "id": "ore"})
        self.assertEqual(result["events"][1],
                         {"time": Decimal("2"), "type": "hardcap", "id": "gem"})

    def test_cap_parameter_matrix(self):
        for cap in ("0", "1", "2", "3", "4", "5"):
            for rate in ("0", "0.5", "2"):
                for threshold in ("0", "1", "3", "7"):
                    with self.subTest(cap=cap, rate=rate, threshold=threshold):
                        self.check({
                            "currencies": {"ore": {"initial": "0", "cap": cap,
                                                   "rate": rate}},
                            "milestones": {"gate": {"currency": "ore",
                                                    "threshold": threshold}},
                        }, "8", "0.5")

    def test_long_constant_rate_cap_jump(self):
        result = run_fast_idle(
            build_model({"currencies": {"ore": {"rate": "1", "cap": "100"}}}),
            Policy(priority=(), mode="idle"), "2419200", "0.05")
        self.assertEqual(result["balances"]["ore"], Decimal(100))
        self.assertEqual(result["events"], [
            {"time": Decimal(100), "type": "hardcap", "id": "ore"},
        ])
        self.assertGreater(result["fixed_ticks_avoided"], 48000000)


if __name__ == "__main__":
    unittest.main()
