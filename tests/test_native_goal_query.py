"""Policy-target queries must stay bounded by recorded source experiments."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "growth-models" / "native_goal_query.py"
spec = importlib.util.spec_from_file_location("native_goal_query", P)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class NativeGoalQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(mod.INPUT.read_text(encoding="utf-8"))

    def test_imr_two_objective_100s_threshold(self):
        out = mod.select(self.snapshot, "imr", ["terminal_currency>=300", "terminal_production>=5"])
        self.assertEqual(out["matching_observed_policy_ids"], ["rank-muscler-5"])
        self.assertFalse(out["automatic_balance_ready"])

    def test_dd_dragon_deadline_and_600s_gold(self):
        out = mod.select(self.snapshot, "dd", ["first_dragon_seconds<=150", "terminal_currency>=2000"])
        self.assertEqual(out["matching_observed_policy_ids"], ["miner-one"])
        rows = {p["policy_id"]: p for p in out["outcomes"]}
        self.assertEqual(rows["idle"]["status"], "observed_outside")
        self.assertIn("first_dragon_seconds:not_observed_within_horizon", rows["click-only"]["reasons"])
        self.assertEqual(rows["miner-reinvest"]["status"], "observed_outside")

    def test_censored_condition_never_implies_failure(self):
        out = mod.select(self.snapshot, "dd", ["first_dragon_seconds<=150"])
        rows = {p["policy_id"]: p for p in out["outcomes"]}
        self.assertEqual(rows["idle"]["status"], "unknown_censored")
        self.assertEqual(rows["click-only"]["status"], "unknown_censored")
        self.assertEqual(rows["miner-one"]["status"], "meets_observed_constraints")

    def test_reject_bad_goal_units_opposite_direction_and_bad_thresholds(self):
        bad = ["first_dragon_seconds>=120", "terminal_currency<=100",
               "terminal_currency>=NaN", "terminal_currency>=Infinity",
               "terminal_currency>=-1", "gold>=20", "terminal_currency=20"]
        for expression in bad:
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                mod.parse_constraint(expression, "dd")
        with self.assertRaises(ValueError):
            mod.select(self.snapshot, "dd", ["terminal_currency>=100", "terminal_currency>=200"])
        with self.assertRaises(ValueError):
            mod.select(self.snapshot, "dd", [])

    def test_bounded_to_single_game_and_source_flags(self):
        fake = json.loads(json.dumps(self.snapshot))
        fake["automatic_balance_ready"] = True
        with self.assertRaises(ValueError):
            mod.select(fake, "imr", ["terminal_currency>=10"])
        with self.assertRaises(ValueError):
            mod.select(self.snapshot, "ad", ["terminal_currency>=1"])


if __name__ == "__main__":
    unittest.main()
