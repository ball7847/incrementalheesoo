"""Regression coverage for user-economy milestone and repeated event pacing."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from balance.experiments import configured_run
from balance.goal_events import validate_goal, goal_times
from balance.grid import design_grid

ROOT = Path(__file__).resolve().parents[1]


def economy():
    return {
        "currencies": {"coins": {"rate": 1}, "shards": {}},
        "prestiges": {
            "ascend": {
                "currency": "coins", "threshold": 2, "reward": "shards",
                "exponent": 1, "reset_currencies": ["coins"],
            }
        },
        "boost_by_balance": {"shards": {"coins": 1}},
        "simulation": {
            "duration": 8, "step": 1,
            "policy": {"mode": "priority", "priority": ["ascend"]},
        },
    }


class RepeatedEventPacingTests(unittest.TestCase):
    def test_actual_reset_events_are_ordinal_and_not_milestones(self):
        config = economy()
        result = configured_run(config, record_samples=False)
        targets = {
            "prestige:ascend#1": validate_goal(config, "prestige:ascend#1"),
            "prestige:ascend#2": validate_goal(config, "prestige:ascend#2"),
            "prestige:ascend#50": validate_goal(config, "prestige:ascend#50"),
        }
        observed = goal_times(result, targets)
        self.assertEqual(observed["prestige:ascend#1"], Decimal(2))
        self.assertEqual(observed["prestige:ascend#2"], Decimal(3))
        self.assertIsNone(observed["prestige:ascend#50"])

    def test_multi_variable_design_uses_true_first_and_second_reset_times(self):
        config = economy()
        report = design_grid(config, {"prestige:ascend#1": 2, "prestige:ascend#2": 3}, {
            "/currencies/coins/rate": (1, 2, 2),
            "/prestiges/ascend/threshold": (2, 3, 2),
        }, verify_half_step=True)
        first = report["best_sample"]
        self.assertEqual(first["values"], {
            "/currencies/coins/rate": Decimal(1),
            "/prestiges/ascend/threshold": Decimal(2),
        })
        self.assertEqual(first["times"]["prestige:ascend#1"], 2)
        self.assertEqual(first["times"]["prestige:ascend#2"], 3)
        self.assertEqual(first["normalized_absolute_timing_error"], 0)
        self.assertEqual(report["goal_definitions"]["prestige:ascend#2"]["occurrence"], 2)
        self.assertFalse(report["automatic_balance_ready"])

    def test_unknown_malformed_and_high_ordinal_goals_fail(self):
        for label in ("prestige:ascend#0", "prestige:ascend#51", "prestige:missing#1",
                      "purchase:none#1", "prestige:ascend#1junk"):
            with self.subTest(label=label), self.assertRaises(ValueError):
                validate_goal(economy(), label)

    def test_cli_prestige_goal_expression(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "economy.json"
            config_path.write_text(json.dumps(economy()), encoding="utf-8")
            cmd = [
                sys.executable, "-m", "balance", "design-grid", str(config_path),
                "--goal", "prestige:ascend#1=2", "--goal", "prestige:ascend#2=3",
                "--vary", "/currencies/coins/rate=1:2:2",
                "--vary", "/prestiges/ascend/threshold=2:3:2",
            ]
            run = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)
            data = json.loads(run.stdout)
            self.assertEqual(Decimal(data["best_sample"]["times"]["prestige:ascend#2"]), 3)


if __name__ == "__main__":
    unittest.main()
