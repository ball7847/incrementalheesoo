"""CLI export safety: sampled economics are editable, not original-game validation."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from balance.experiments import configured_run
from balance.model import load_config

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "balance" / "examples" / "two-goal-economy.json"


def command(output, *more):
    return [
        sys.executable, "-m", "balance", "design", str(EXAMPLE),
        "--goal", "first_upgrade=3", "--goal", "second_unlock=6",
        "--parameter", "/currencies/coins/rate",
        "--best-config", str(output), *more,
    ]


class DesignExportTests(unittest.TestCase):
    def run_cli(self, output, *more):
        return subprocess.run(command(output, *more), cwd=ROOT, text=True, capture_output=True, timeout=30)

    def test_export_can_be_resimulated_against_goals(self):
        with tempfile.TemporaryDirectory() as temp:
            exported = Path(temp) / "candidate.json"
            run = self.run_cli(exported, "--low", "1", "--high", "3",
                               "--samples", "3", "--verify-half-step", "--require-deadlines")
            self.assertEqual(run.returncode, 0, run.stderr)
            payload = json.loads(run.stdout)
            self.assertEqual(Decimal(payload["best_sample"]["value"]), Decimal(2))
            config = load_config(exported)
            self.assertEqual(Decimal(config["currencies"]["coins"]["rate"]), Decimal(2))
            self.assertEqual(configured_run(config, record_samples=False)["milestones"],
                             {"first_upgrade": Decimal(3), "second_unlock": Decimal(6)})
            self.assertEqual(Decimal(load_config(EXAMPLE)["currencies"]["coins"]["rate"]), Decimal(1))

    def test_refuse_export_when_goal_never_reached(self):
        with tempfile.TemporaryDirectory() as temp:
            exported = Path(temp) / "invalid.json"
            run = self.run_cli(exported, "--low", "0.2", "--high", "0.4", "--samples", "3")
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("missing milestones", run.stderr)
            self.assertFalse(exported.exists())

    def test_refuse_export_when_deadline_gate_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            exported = Path(temp) / "late.json"
            run = self.run_cli(exported, "--low", "1", "--high", "1.5", "--samples", "2", "--require-deadlines")
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("does not meet every required deadline", run.stderr)
            self.assertFalse(exported.exists())


if __name__ == "__main__":
    unittest.main()
