"""Regression tests for observed original Chromium policy frontiers."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "native_policy_frontiers", ROOT / "growth-models" / "native_policy_frontiers.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class NativePolicyFrontiersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = {
            game: json.loads(path.read_text(encoding="utf-8"))
            for game, path in MODULE.SOURCES.items()
        }
        cls.output = json.loads(MODULE.OUTPUT.read_text(encoding="utf-8"))

    def test_frozen_snapshot_reproduces_source_data(self):
        self.assertEqual(MODULE.build(self.source["imr"], self.source["dd"]), self.output)
        self.assertFalse(self.output["automatic_balance_ready"])
        self.assertFalse(self.output["normal_human_play_verified"])
        self.assertFalse(self.output["independent_reference_crosscheck"])

    def test_imr_same_game_objective_frontier(self):
        game = next(g for g in self.output["games"] if g["game_id"] == "imr")
        rows = {p["policy_id"]: p for p in game["policies"]}
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows["rank-muscler-5"]["frontier_status"], "nondominated_observed")
        self.assertEqual(rows["rank-muscler-5"]["objectives"]["terminal_currency"], 307.82500000000584)
        self.assertIn("rank-muscler-5", rows["rank-muscler-3"]["dominated_by"])
        self.assertEqual(rows["rank-muscler-3"]["objectives"]["terminal_production"], 4)

    def test_dd_censored_and_two_distinct_objectives(self):
        game = next(g for g in self.output["games"] if g["game_id"] == "dd")
        rows = {p["policy_id"]: p for p in game["policies"]}
        self.assertEqual(len(rows), 5)
        self.assertIsNone(rows["click-only"]["objectives"]["first_dragon_seconds"])
        self.assertEqual(rows["click-only"]["frontier_status"], "unassessable_censored_goal")
        self.assertEqual(rows["miner-one"]["objectives"]["first_dragon_seconds"], 120)
        self.assertEqual(rows["miner-one"]["frontier_status"], "nondominated_observed")
        self.assertEqual(rows["miner-reinvest"]["frontier_status"], "nondominated_observed")
        self.assertEqual(rows["miner-buy-max"]["dominated_by"], ["miner-reinvest"])

    def test_never_dominate_with_missing_measurement(self):
        a = {"objectives": {"first_dragon_seconds": None, "terminal_currency": 9999999}}
        b = {"objectives": {"first_dragon_seconds": 120, "terminal_currency": 1}}
        direction = {"first_dragon_seconds": "min", "terminal_currency": "max"}
        self.assertFalse(MODULE.dominates(a, b, direction))
        self.assertFalse(MODULE.dominates(b, a, direction))

    def test_duplicate_policy_and_nonfinite_values_are_rejected(self):
        sample = json.loads(json.dumps(self.source["imr"]))
        sample["policies"][1]["policy"] = sample["policies"][0]["policy"]
        with self.assertRaises(AssertionError):
            MODULE.build(sample, self.source["dd"])
        for invalid in ("NaN", "-1", "Infinity"):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    MODULE.numeric(invalid)


if __name__ == "__main__":
    unittest.main()
