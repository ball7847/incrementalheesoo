"""Cross-producer upgrade arithmetic and real TPT baseline boundary guard."""
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import unittest

from balance.engine import production
from balance.experiments import configured_run
from balance.model import build_model, load_config
from balance.reporting import dependency_graph

ROOT = Path(__file__).resolve().parents[1]


def economy():
    return {
        "currencies": {
            "coins": {"initial": "100", "rate": "1"},
            "tokens": {"initial": "100"},
        },
        "actions": {
            "drill": {"cost": {"coins": "1"}, "max_level": 2,
                      "production": {"coins": "2"}},
            "excavator": {"cost": {"coins": "1"}, "max_level": 1,
                          "production": {"coins": "3"}},
            "boost-drill-2": {"cost": {"tokens": "1"}, "max_level": 1,
                              "boost_actions": {"drill": "2"}},
            "boost-drill-3": {"cost": {"tokens": "1"}, "max_level": 1,
                              "boost_actions": {"drill": "3"}},
            "global": {"cost": {"tokens": "1"}, "max_level": 1,
                       "multiplier": {"coins": "2"}},
        },
        "simulation": {
            "duration": "0", "step": "1",
            "policy": {"mode": "priority",
                       "priority": [
                           "drill", "excavator", "boost-drill-2",
                           "boost-drill-3", "global"],
                       "max_per_step": 10},
        },
    }


class TargetedProducerUpgradeTests(unittest.TestCase):
    def test_stacked_producer_boosts_compose_before_global(self):
        result = configured_run(economy())
        # drill L2: 2*2*(2*3)=24; excavator L1: 3;
        # currency base:1 => 28; global ×2 => 56.
        self.assertEqual(result["samples"][0]["rates"]["coins"], Decimal(56))
        self.assertEqual(result["levels"]["drill"], 2)
        self.assertEqual(result["levels"]["boost-drill-2"], 1)
        self.assertEqual(result["levels"]["boost-drill-3"], 1)
        self.assertEqual(result["levels"]["global"], 1)

    def test_without_global_or_targeted_boost_legacy_arithmetic(self):
        config = economy()
        del config["actions"]["boost-drill-2"]
        del config["actions"]["boost-drill-3"]
        del config["actions"]["global"]
        config["simulation"]["policy"]["priority"] = ["drill", "excavator"]
        result = configured_run(config)
        self.assertEqual(result["samples"][0]["rates"]["coins"], Decimal(8))

    def test_target_other_producer_does_not_change_drill(self):
        config = economy()
        config["actions"]["boost-drill-2"]["boost_actions"] = {"excavator": "2"}
        config["actions"]["boost-drill-3"]["boost_actions"] = {"excavator": "3"}
        # base1 + drill4 + excavator(3×2×3)=18 =>23, global×2=46
        self.assertEqual(configured_run(config)["samples"][0]["rates"]["coins"],
                         Decimal(46))

    def test_unsupported_producer_links_rejected(self):
        config = economy()
        config["actions"]["boost-drill-2"]["boost_actions"] = {"missing": "2"}
        with self.assertRaisesRegex(ValueError, "does not exist"):
            build_model(config)
        config = economy()
        config["actions"]["boost-drill-2"]["boost_actions"] = {"global": "2"}
        with self.assertRaisesRegex(ValueError, "no additive production"):
            build_model(config)
        config = economy()
        config["actions"]["boost-drill-2"]["boost_actions"] = {"drill": "0.5"}
        with self.assertRaisesRegex(ValueError, "must be >= 1"):
            build_model(config)

    def test_original_game_tpt_buy_now_baseline_unchanged(self):
        original = load_config(
            ROOT / "balance/examples/tpt-p11-source-cache-buy-now.json")
        result = configured_run(original, record_samples=False)
        resets = [x["time"] for x in result["events"]
                  if x["type"] == "prestige" and x["id"] == "p"]
        self.assertEqual(resets[:2], [Decimal(0), Decimal("10.05")])
        proposed = deepcopy(original)
        proposed["actions"]["p11-special-boost"] = {
            "cost": {"points": "1"}, "max_level": 1,
            "boost_actions": {"p11": "2"},
        }
        proposed["simulation"]["policy"]["priority"].append("p11-special-boost")
        changed = configured_run(proposed, record_samples=False)
        purchases = [x["time"] for x in changed["events"]
                     if x["type"] == "purchase" and x["id"] == "p11-special-boost"]
        resets_after = [x["time"] for x in changed["events"]
                        if x["type"] == "prestige" and x["id"] == "p"]
        self.assertEqual(len(purchases), 1)
        self.assertGreater(purchases[0], Decimal(0))
        self.assertLess(resets_after[1], Decimal("10.05"))
        self.assertFalse("original_runtime_verified" in changed)

    def test_dependency_graph_has_targeted_producer_edge(self):
        graph = dependency_graph(economy())
        self.assertIn('"boost-drill-2" -> "drill" [label="boosts producer"]', graph)


if __name__ == "__main__":
    unittest.main()
