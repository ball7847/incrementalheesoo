"""Bounded multi-dimensional economy design tests."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from balance.grid import design_grid, apply_candidate
from balance.experiments import configured_run

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "balance" / "examples" / "two-goal-economy.json"


def fixture():
    return json.loads(SOURCE.read_text(encoding="utf-8"))


class DesignGridTests(unittest.TestCase):
    def test_two_parameter_grid_exact_fitness_and_order(self):
        raw = fixture()
        report = design_grid(raw, {"first_upgrade": 3, "second_unlock": 6}, {
            "/currencies/coins/rate": (1, 3, 3),
            "/milestones/first_upgrade/threshold": (6, 8, 2),
        }, verify_half_step=True)
        self.assertEqual(report["candidate_count"], 6)
        self.assertEqual(report["estimated_max_total_ticks"], 6 * 13 * 3)
        best = report["best_sample"]
        self.assertEqual(best["values"], {
            "/currencies/coins/rate": Decimal(2),
            "/milestones/first_upgrade/threshold": Decimal(6),
        })
        self.assertEqual(best["times"], {"first_upgrade": Decimal(3), "second_unlock": Decimal(6)})
        self.assertEqual(best["normalized_absolute_timing_error"], 0)
        self.assertEqual(best["tick_disagreement_seconds"], {"first_upgrade": 0, "second_unlock": 0})
        self.assertFalse(report["global_optimum_proven"])
        self.assertFalse(report["automatic_balance_ready"])
        self.assertEqual(raw["currencies"]["coins"]["rate"], "1")

    def test_three_axis_grid_count_and_budget(self):
        raw = fixture()
        variation = {
            "/currencies/coins/rate": (1, 2, 2),
            "/milestones/first_upgrade/threshold": (6, 8, 2),
            "/milestones/second_unlock/threshold": (12, 14, 2),
        }
        output = design_grid(raw, {"first_upgrade": 3}, variation)
        self.assertEqual(output["candidate_count"], 8)
        with self.assertRaisesRegex(ValueError, "exceeds budget"):
            design_grid(raw, {"first_upgrade": 3}, variation, max_candidates=7)

    def test_missing_goals_are_not_invented(self):
        output = design_grid(fixture(), {"first_upgrade": 3, "second_unlock": 6}, {
            "/currencies/coins/rate": ("0.1", "0.2", 2),
            "/milestones/first_upgrade/threshold": (6, 7, 2),
        })
        self.assertTrue(all(not row["complete"] for row in output["candidates"]))
        self.assertTrue(all(row["normalized_absolute_timing_error"] is None for row in output["candidates"]))

    def test_tick_budget_and_fixed_scheduler(self):
        raw = fixture()
        raw["simulation"]["step"] = "0.000001"
        with self.assertRaisesRegex(ValueError, "Estimated tick budget"):
            design_grid(raw, {"first_upgrade": 3}, {
                "/currencies/coins/rate": (1, 2, 2),
                "/milestones/first_upgrade/threshold": (6, 8, 2),
            }, verify_half_step=True)
        with self.assertRaisesRegex(ValueError, "simulation settings are fixed"):
            design_grid(fixture(), {"first_upgrade": 3}, {
                "/simulation/duration": (12, 20, 2),
                "/currencies/coins/rate": (1, 3, 2),
            })

    def test_cli_export_remains_simulatable(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "economy.json"
            run = subprocess.run([
                sys.executable, "-m", "balance", "design-grid", str(SOURCE),
                "--goal", "first_upgrade=3", "--goal", "second_unlock=6",
                "--vary", "/currencies/coins/rate=1:3:3",
                "--vary", "/milestones/first_upgrade/threshold=6:8:2",
                "--verify-half-step", "--require-deadlines", "--best-config", str(output),
            ], cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)
            payload = json.loads(run.stdout)
            self.assertEqual(payload["candidate_count"], 6)
            self.assertTrue(payload["best_sample"]["meets_all_deadlines"])
            economy = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(economy["currencies"]["coins"]["rate"], "2")
            self.assertEqual(Decimal(economy["milestones"]["first_upgrade"]["threshold"]), Decimal(6))
            achieved = configured_run(economy, record_samples=False)["milestones"]
            self.assertEqual(achieved, {"first_upgrade": Decimal(3), "second_unlock": Decimal(6)})

    def test_reject_unsafe_input_and_duplicate_dimensions(self):
        raw = fixture()
        base = {"/currencies/coins/rate": (1, 2, 2)}
        with self.assertRaisesRegex(ValueError, "two or three"):
            design_grid(raw, {"first_upgrade": 3}, base)
        with self.assertRaisesRegex(ValueError, "Maximum 25"):
            design_grid(raw, {"first_upgrade": 3}, {
                **base, "/milestones/first_upgrade/threshold": (6, 9, 26)
            })
        with self.assertRaisesRegex(ValueError, "Unknown goal"):
            design_grid(raw, {"unregistered": 3}, {
                **base, "/milestones/first_upgrade/threshold": (6, 8, 2)
            })
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "should-not-exist.json"
            run = subprocess.run([
                sys.executable, "-m", "balance", "design-grid", str(SOURCE),
                "--goal", "first_upgrade=3",
                "--vary", "/currencies/coins/rate=1:3:3",
                "--vary", "/currencies/coins/rate=1:3:3",
                "--best-config", str(output),
            ], cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("Duplicate design parameter", run.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
