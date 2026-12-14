"""Prestige interval targets are not cumulative arrival times."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from balance.experiments import configured_run
from balance.goal_events import validate_goal, goal_times
from balance.model import load_config
from balance.grid import design_grid
from balance.policy_portfolio import policy_portfolio

ROOT = Path(__file__).resolve().parents[1]
ECONOMY = ROOT / "balance/examples/reset-recovery-economy.json"


class CycleGoalTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(ECONOMY)

    def test_interval_is_difference_not_second_lifetime_time(self):
        result = configured_run(self.config, record_samples=False)
        labels = ["prestige:ascend#1", "prestige:ascend#2", "cycle:ascend#1", "cycle:ascend#2"]
        observed = goal_times(result, {label: validate_goal(self.config, label) for label in labels})
        self.assertEqual(observed["prestige:ascend#1"], Decimal(3))
        self.assertEqual(observed["prestige:ascend#2"], Decimal(6))
        self.assertEqual(observed["cycle:ascend#1"], Decimal(3))
        self.assertEqual(observed["cycle:ascend#2"], Decimal(3))
        self.assertNotEqual(observed["cycle:ascend#1"], observed["prestige:ascend#2"])

    def test_not_enough_events_reports_null(self):
        config = deepcopy(self.config)
        config["simulation"]["duration"] = "4"
        actual = configured_run(config, record_samples=False)
        target = "cycle:ascend#1"
        self.assertIsNone(goal_times(actual, {target: validate_goal(config, target)})[target])
        with self.assertRaisesRegex(ValueError, "between 1 and 50"):
            validate_goal(config, "cycle:ascend#51")
        with self.assertRaisesRegex(ValueError, "Unknown cycle"):
            validate_goal(config, "cycle:other#1")

    def test_policy_portfolio_and_grid_share_cycle_semantics(self):
        policies = [
            {"name": "fast", "mode": "priority", "priority": ["ascend", "generator"]},
            {"name": "manual", "mode": "manual", "priority": ["ascend", "generator"],
             "manual_interval": 2},
        ]
        report = policy_portfolio(self.config, policies, {"cycle:ascend#1": 3})
        fast = report["policies"][0]
        self.assertEqual(fast["goal_times"]["cycle:ascend#1"], Decimal(3))
        self.assertEqual(fast["prestige_cycle_intervals_seconds"]["ascend"][0]["seconds"], Decimal(3))
        grid = design_grid(self.config, {"cycle:ascend#1": 3}, {
            "/currencies/coins/rate": (1, 2, 2),
            "/prestiges/ascend/threshold": (7, 8, 2),
        })
        self.assertEqual(grid["goal_definitions"]["cycle:ascend#1"]["type"], "cycle")
        self.assertTrue(any(candidate["times"]["cycle:ascend#1"] is not None
                            for candidate in grid["candidates"]))

    def test_cli_cycle_goal(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "policies.json"
            file.write_text(json.dumps({
                "policies": [
                    {"name": "fast", "mode": "priority", "priority": ["ascend", "generator"]},
                    {"name": "idle", "mode": "idle", "priority": []}
                ],
                "goals": {"cycle:ascend#1": 3}
            }), encoding="utf-8")
            result = subprocess.run([
                sys.executable, "-m", "balance", "policy-portfolio", str(ECONOMY), str(file)
            ], cwd=ROOT, text=True, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            output = json.loads(result.stdout)
            self.assertEqual(Decimal(output["policies"][0]["goal_times"]["cycle:ascend#1"]), 3)
            self.assertIsNone(output["policies"][1]["goal_times"]["cycle:ascend#1"])


if __name__ == "__main__":
    unittest.main()
