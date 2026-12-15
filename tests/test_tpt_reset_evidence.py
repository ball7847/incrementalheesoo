import tempfile
import json
from pathlib import Path
import shutil
import unittest

from balance.tpt_reset_evidence import build_tpt_reset_evidence


class TptResetEvidenceTests(unittest.TestCase):
    def test_all_callback_source_and_observation_groups(self):
        report = build_tpt_reset_evidence()
        self.assertEqual(report["original_reset_callbacks_in_AST"], 28)
        self.assertEqual(report["scoped_original_callbacks_executed"], 28)
        self.assertEqual(report["execution_groups"],
                         {"first_five": 5, "next_ten": 10, "final_thirteen": 13})
        self.assertEqual(report["early_integrated_scenarios"], 24)
        self.assertEqual(len(report["early_integrated_sampled_layers"]), 8)
        self.assertFalse(report["all_28_layer_full_reset_state_certified"])
        self.assertFalse(report["automatically_balance_eligible"])
        for row in report["original_reset_callback_records"]:
            self.assertTrue(row["callback_directly_executed_in_original_vm"])
            self.assertTrue(row["original_source_refs"])
            self.assertFalse(row["full_game_reset_semantics_certified"])

    def test_source_ast_and_early_runtime_are_distinct(self):
        report = build_tpt_reset_evidence()
        records = {row["layer"]: row for row in report["original_reset_callback_records"]}
        self.assertTrue(records["p"]["whole_rowreset_final_field_sampled"])
        self.assertFalse(records["ai"]["whole_rowreset_final_field_sampled"])
        self.assertIn("upgrades", records["p"]["declared_keep_field_candidates"])

    def test_tampered_sha_must_fail(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            dst = Path(directory) / "games" / "tpt"
            dst.mkdir(parents=True)
            for name in (
                "all-reset-effect-map.json",
                "five-layer-reset-samples.json",
                "other-reset-callbacks-samples.json",
                "remaining-reset-callbacks-samples.json",
                "early-integrated-rowreset-samples.json",
            ):
                shutil.copyfile(root / "games" / "tpt" / name, dst / name)
            data = json.loads((dst / "all-reset-effect-map.json").read_text())
            data["source_sha256"] = "different"
            (dst / "all-reset-effect-map.json").write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                build_tpt_reset_evidence(root=directory)


if __name__ == "__main__":
    unittest.main()
