"""Multi-goal designer: reachable, missing, sensitivity and CLI regression."""
from decimal import Decimal
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

from balance.designer import design_sweep

ROOT = Path(__file__).resolve().parents[1]


def fixture():
    return {
        "currencies": {"coins": {"rate": 1}},
        "milestones": {
            "early": {"currency": "coins", "threshold": 6},
            "late": {"currency": "coins", "threshold": 12},
        },
        "simulation": {"duration": 12, "step": 1, "policy": {"mode": "idle"}},
    }


class MultiGoalDesignerTest(unittest.TestCase):
    def test_exact_two_goal_design_and_half_step(self):
        report = design_sweep(fixture(), {"early": 3, "late": 6},
                              "/currencies/coins/rate", 1, 3, samples=3, verify_half_step=True)
        best = report["best_sample"]
        self.assertEqual(best["value"], Decimal(2))
        self.assertEqual(best["times"], {"early": Decimal(3), "late": Decimal(6)})
        self.assertEqual(best["normalized_absolute_timing_error"], 0)
        self.assertEqual(best["tick_disagreement_seconds"], {"early": 0, "late": 0})
        self.assertEqual([entry["value"] for entry in report["candidates"]], [Decimal(2), Decimal(3), Decimal(1)])
        self.assertFalse(report["automatic_balance_ready"])
        self.assertFalse(report["original_runtime_verified"])

    def test_nonarrival_is_missing_not_zero(self):
        config = fixture()
        config["simulation"]["duration"] = 6
        report = design_sweep(config, {"early": 3, "late": 6}, "/currencies/coins/rate", "1", "2", samples=2)
        slow = next(x for x in report["candidates"] if x["value"] == 1)
        self.assertIsNone(slow["times"]["late"])
        self.assertEqual(slow["missing_targets"], ["late"])
        self.assertIsNone(slow["normalized_absolute_timing_error"])
        self.assertFalse(slow["complete"])

    def test_invalid_goals_and_bounds(self):
        cases = [
            ({"unknown": 2}, 1, 3),
            ({"early": 0}, 1, 3),
            ({"early": 13}, 1, 3),
            ({"early": 2}, 3, 1),
        ]
        for goals, low, high in cases:
            with self.subTest(goals=goals, low=low):
                with self.assertRaises(ValueError):
                    design_sweep(fixture(), goals, "/currencies/coins/rate", low, high)
        with self.assertRaises(ValueError):
            design_sweep(fixture(), {"early": 3}, "currencies/coins/rate", 1, 3)
        with self.assertRaises(ValueError):
            design_sweep(fixture(), {"early": 3}, "/currencies/coins/rate", 1, 3, samples=102)

    def test_cli_json_output(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.json"
            path.write_text(json.dumps(fixture()), encoding="utf-8")
            command = [
                sys.executable, "-m", "balance", "design", str(path),
                "--goal", "early=3", "--goal", "late=6",
                "--parameter", "/currencies/coins/rate",
                "--low", "1", "--high", "3", "--samples", "3",
                "--verify-half-step",
            ]
            run = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)
            data = json.loads(run.stdout)
            self.assertEqual(data["best_sample"]["value"], "2")
            self.assertEqual(Decimal(data["best_sample"]["half_step_times"]["late"]), Decimal(6))


if __name__ == "__main__":
    unittest.main()
