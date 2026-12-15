"""Checkpoints must preserve the exact fixed-tick event-processed state."""
import json
from pathlib import Path
import tempfile
import unittest
from decimal import Decimal

from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.structural_scenario_cli import evaluate_structural_scenario, main


ROOT = Path(__file__).resolve().parents[1]


class RepresentativeCheckpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = json.loads((
            ROOT / "balance/examples/automation-layer-prestige-scenario.json"
        ).read_text(encoding="utf-8"))

    def test_snapshots_match_independently_stopped_fixed_tick_runs(self):
        spec = dict(self.base, checkpoint_times=["0", "2", "5", "7", "9"])
        economy = build_model(spec["economy"])
        structure = build_structure(
            spec["structure"], currencies=list(economy.currencies),
            actions=list(economy.actions))
        checkpoints = [Decimal(v) for v in spec["checkpoint_times"]]
        modes = []
        for accelerated in (False, True):
            output = run_automation_lifecycle(
                economy, structure, "9", "1",
                reset_schedule=spec["reset_schedule"],
                checkpoint_times=spec["checkpoint_times"],
                accelerated=accelerated)
            self.assertEqual([x["time"] for x in output["checkpoint_snapshots"]],
                             checkpoints)
            for checkpoint in output["checkpoint_snapshots"]:
                time = checkpoint["time"]
                short_schedule = [
                    x for x in spec["reset_schedule"]
                    if Decimal(x["time"]) <= time
                ]
                reference = run_automation_lifecycle(
                    economy, structure, time, "1",
                    reset_schedule=short_schedule)
                self.assertEqual(checkpoint["state"], reference["state"])
                self.assertEqual(checkpoint["events_so_far"], len(reference["events"]))
                self.assertEqual(checkpoint["executed_actions"],
                                 reference["executed_actions"])
            modes.append(output["checkpoint_snapshots"])
        self.assertEqual(modes[0], modes[1])

    def test_long_horizon_checkpoint_cannot_be_skipped(self):
        economy = build_model({"currencies": {"ore": {"rate": "1"}}})
        structure = build_structure({}, currencies=["ore"], actions=[])
        result = run_automation_lifecycle(
            economy, structure, "2419200", "0.05",
            checkpoint_times=["0", "100", "2419200"],
            accelerated=True, max_ticks=50000000, max_evaluations=1000)
        self.assertEqual([item["time"] for item in result["checkpoint_snapshots"]],
                         [Decimal(0), Decimal(100), Decimal(2419200)])
        self.assertEqual(result["checkpoint_snapshots"][1]["state"]["balances"]["ore"],
                         Decimal(100))
        self.assertEqual(result["tick_evaluations"], 3)
        self.assertEqual(result["state"]["balances"]["ore"], Decimal(2419200))
        self.assertGreater(result["fixed_ticks_avoided"], 48000000)

    def test_cli_checkpoint_json_and_acceleration_metadata(self):
        spec = dict(self.base, checkpoint_times=["0", "2", "5", "9"],
                    accelerated=True, max_ticks=1000)
        result = evaluate_structural_scenario(spec)
        self.assertEqual(result["evaluation_mode"], "conservative_event_jump_synthetic")
        self.assertEqual(len(result["checkpoint_snapshots"]), 4)
        self.assertEqual(result["checkpoint_snapshots"][2]["state"]["reset_counts"],
                         {"rebirth": 1})
        with tempfile.TemporaryDirectory() as temp:
            input_path = Path(temp) / "scenario.json"
            output_path = Path(temp) / "result.json"
            input_path.write_text(json.dumps(spec), encoding="utf-8")
            main([str(input_path), "--output", str(output_path)])
            serialized = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(serialized["checkpoint_snapshots"][1]["time"], "2")
            self.assertEqual(serialized["checkpoint_snapshots"][2]["time"], "5")
            self.assertEqual(serialized["scheduled_reset_count"], 1)
            self.assertFalse(serialized["source_game_parity_verified"])

    def test_fail_closed_invalid_checkpoint_vector(self):
        economy = build_model({"currencies": {"ore": {"rate": 1}}})
        structure = build_structure({}, currencies=["ore"], actions=[])
        for checkpoints in (["2", "1"], ["1", "1"], ["1.5"], ["11"],
                            [0.5], "1", list(range(101))):
            with self.subTest(checkpoints=checkpoints), self.assertRaises(ValueError):
                run_automation_lifecycle(
                    economy, structure, "10", "1",
                    accelerated=True, checkpoint_times=checkpoints)


if __name__ == "__main__":
    unittest.main()
