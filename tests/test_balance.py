from decimal import Decimal
import unittest

from balance.engine import Policy, cost, production, run
from balance.experiments import fit_deadline, sensitivity
from balance.model import build_model
from balance.reporting import dependency_graph, summarize


def scenario():
    return {
        "currencies": {"a": {"rate": 1}, "b": {}},
        "actions": {"generator": {"cost": {"a": 2}, "ratio": 2, "production": {"a": 2}, "max_level": 1}},
        "milestones": {"goal": {"currency": "a", "threshold": 6},
                       "retained": {"currency": "b", "threshold": 2}},
        "prestiges": {"reset": {"currency": "a", "threshold": 6, "reward": "b", "exponent": "0.5",
                               "reset_currencies": ["a"], "reset_actions": ["generator"]}},
        "boost_by_balance": {"b": {"a": 1}},
        "simulation": {"duration": 12, "step": 1, "policy": {"priority": ["reset", "generator"]}},
    }


class BalanceTest(unittest.TestCase):
    def test_purchase_reset_timing_and_retained_milestone(self):
        result = run(build_model(scenario()), Policy(("reset", "generator")), 7, 1)
        summary = summarize(result)
        self.assertEqual(summary["first_event_times"]["purchase/generator"], Decimal(2))
        self.assertEqual(summary["first_event_times"]["prestige/reset"], Decimal(4))
        self.assertEqual(result["milestones"]["goal"], Decimal(4))
        self.assertEqual(result["milestones"]["retained"], Decimal(6))
        self.assertEqual(result["samples"][4]["balances"], {"a": 0, "b": 1})
        self.assertEqual(result["samples"][4]["rates"]["a"], 2)

    def test_cost_scaling_and_softcap_order(self):
        raw = scenario()
        raw["actions"]["generator"].update({"scaling_start": 1, "scaling_ratio": 3, "multiplier": {"a": 2}})
        raw["currencies"]["a"].update({"softcap_start": "4", "softcap_power": "0.5"})
        model = build_model(raw)
        self.assertEqual(cost(model.actions["generator"], 2), {"a": Decimal(24)})
        rates, entered = production(model, {"a": Decimal(0), "b": Decimal(1)}, {"generator": 1})
        self.assertEqual(rates["a"], Decimal(4) * Decimal(3).sqrt())
        self.assertEqual(entered, {"a"})

    def test_hardcap_unreachable_and_idle_partial_tick(self):
        raw = scenario()
        raw["currencies"]["a"]["cap"] = 4
        model = build_model(raw)
        idle = run(model, Policy((), mode="idle"), "3.5", 1)
        self.assertEqual(idle["samples"][-1]["balances"]["a"], Decimal("3.5"))
        active = run(model, Policy(("generator", "reset")), 12, 1)
        self.assertIn({"id": "goal", "type": "cap_below_threshold"}, active["diagnostics"])
        self.assertNotIn("goal", active["milestones"])
        self.assertIn("hardcap/a", summarize(active)["first_event_times"])

    def test_same_tick_loop_is_reported_and_stops(self):
        raw = {
            "currencies": {"a": {"rate": 1}, "b": {}},
            "prestiges": {
                "left": {"currency": "a", "threshold": 1, "reward": "b",
                         "exponent": 1, "reset_currencies": ["a"]},
                "right": {"currency": "b", "threshold": 1, "reward": "a",
                          "exponent": 1, "reset_currencies": ["b"]},
            },
        }
        result = run(build_model(raw), Policy(("left", "right")), 1, 1)
        self.assertEqual(result["diagnostics"], [{"type": "same_tick_cycle", "time": Decimal(1)}])
        self.assertEqual(len(result["events"]), 2)

    def test_manual_activation_and_milestone_dependencies(self):
        raw = scenario()
        raw["milestones"]["start"] = {"currency": "a", "threshold": 3}
        raw["milestones"]["goal"]["requires"] = ["start"]
        result = run(build_model(raw), Policy(("generator",), mode="manual", requires="start"), 6, 1)
        self.assertEqual(result["milestones"]["start"], 3)
        self.assertEqual(summarize(result)["first_event_times"]["purchase/generator"], 3)
        self.assertEqual(result["milestones"]["goal"], 5)
        raw["milestones"]["start"]["requires"] = ["goal"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            build_model(raw)

    def test_fit_and_factorial(self):
        raw = scenario()
        raw["simulation"]["policy"] = {"mode": "idle"}
        solution = fit_deadline(raw, "goal", 3, "/currencies/a/rate", 1, 3)
        self.assertEqual(solution["value"], 2)
        self.assertEqual(solution["time"], 3)
        results = sensitivity(raw, "goal", {"/currencies/a/rate": 2, "/milestones/goal/threshold": 2})
        self.assertEqual([row["time"] for row in results["cases"]], [6, 12, 3, 6])
        self.assertEqual(results["interactions"][0]["time_interaction"], -3)
        self.assertIn('"reset" -> "a" [label="resets"]', dependency_graph(raw))


if __name__ == "__main__":
    unittest.main()
