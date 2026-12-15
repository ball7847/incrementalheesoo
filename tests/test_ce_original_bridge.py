"""Real CE original source inventory and bounded 33ms currency replay tests."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from balance.ce_original_bridge import (
    MINED_SOURCE_PIN, _segment_model, ce_original_economy_bridge,
)
from balance.experiments import configured_run

ROOT = Path(__file__).resolve().parents[1]


class CalculatorOriginalBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = ce_original_economy_bridge()

    def test_all_187_source_records_are_accounted_for_and_not_claimed_as_parity(self):
        report = self.report
        self.assertEqual(report["game_id"], "ce")
        self.assertEqual(report["source_commit"], MINED_SOURCE_PIN)
        self.assertEqual(report["source_record_count"], 187)
        self.assertEqual(report["source_record_counts_by_kind"]["upgrade"], 69)
        self.assertEqual(report["source_record_counts_by_kind"]["generator"], 6)
        self.assertEqual(report["source_record_counts_by_kind"]["formula"], 11)
        self.assertEqual(len(report["source_inventory_element_coverage"]), 187)
        self.assertTrue(all("source_evidence" in record
                            for record in report["source_inventory_element_coverage"]))
        self.assertTrue(all(record["generic_model_status"]
                            == "not_converted_to_executable_original_rule"
                            for record in report["source_inventory_element_coverage"]))
        self.assertFalse(report["full_original_game_covered"])
        self.assertFalse(report["automatic_balance_ready"])
        self.assertFalse(report["source_original_browser_json_bytes_independently_verified"])

    def test_actual_ce_five_source_shop_policies_and_first_purchases(self):
        policies = {x["policy"]: x for x in self.report["original_policies"]}
        self.assertEqual(len(policies), 5)
        self.assertEqual(policies["cpu-first"]["first_cpu_purchase_ms"], 129822)
        self.assertEqual(policies["cpu-first"]["first_base_purchase_ms"], 136983)
        self.assertEqual(policies["base-first"]["first_base_purchase_ms"], 134574)
        self.assertEqual(policies["base-first"]["first_cpu_purchase_ms"], 144111)
        self.assertIsNone(policies["no-buy"]["first_cpu_purchase_ms"])
        self.assertIsNone(policies["no-buy"]["first_base_purchase_ms"])
        self.assertEqual(policies["cpu-first"]["final_money_rate_per_second"],
                         Decimal("0.0042"))
        self.assertEqual(policies["no-buy"]["final_money_rate_per_second"],
                         Decimal("0.0021"))

    def test_original_shop_prices_and_cpu_effect_are_source_verified(self):
        report = self.report
        self.assertEqual(report["first_tier_source_shop_cost_money"],
                         {"cpu": Decimal("0.02"), "base": Decimal("0.03")})
        self.assertEqual(report["verified_source_shop_purchase_debit_count"], 6)
        self.assertEqual(report["first_cpu_effect_rate_ratio_from_original_policies"],
                         Decimal(2))

    def test_shop_debit_mismatch_rejected_without_price_guessing(self):
        observations = json.loads(
            (ROOT / "games/ce/cpu-base-purchase-order-samples.json").read_text())
        observations["scenarios"][0]["events"][0]["money_after"] = "0.0000278"
        with TemporaryDirectory() as directory:
            path = Path(directory) / "tampered-ce.json"
            path.write_text(json.dumps(observations))
            with self.assertRaisesRegex(ValueError, "purchase debit diverges"):
                ce_original_economy_bridge(observations_path=path)

    def test_generic_engine_matches_original_constant_money_intervals(self):
        report = self.report
        self.assertEqual(report["status"], "scoped_original_money_intervals_exact")
        self.assertEqual(report["original_policy_count"], 5)
        self.assertGreater(report["replayed_stable_interval_count"], 5)
        self.assertEqual(report["replayed_stable_interval_count"],
                         report["exact_replayed_stable_interval_count"])
        self.assertTrue(all(row["all_eligible_intervals_matched"]
                            for row in report["original_policies"]))
        for entry in report["source_scoped_money_replays"]:
            self.assertEqual(entry["money_delta"], 0)
            self.assertEqual(entry["original_money_rate"],
                             entry["simulated_money_rate"])
            self.assertEqual((entry["end_game_ms"] - entry["start_game_ms"]) % 33, 0)

    def test_source_grounded_145002_to_150018_all_policies(self):
        original = json.loads(
            (ROOT / "games/ce/cpu-base-purchase-order-samples.json").read_text())
        for source in original["scenarios"]:
            before, after = [
                row for row in source["checkpoints"]
                if row["elapsed_ms"] in (145002, 150018)]
            model = _segment_model(before, after)
            result = configured_run(model, record_samples=False)
            self.assertEqual(result["samples"][-1]["balances"]["money"],
                             Decimal(after["money"]))
            self.assertEqual(result["samples"][-1]["rates"]["money"],
                             Decimal(after["money_per_second"]))

    def test_inventory_tamper_and_unobserved_policy_fail_closed(self):
        original = json.loads((ROOT / "games/ce/records.json").read_text())
        with TemporaryDirectory() as temp:
            path = Path(temp) / "records.json"
            broken = deepcopy(original)
            broken.pop()
            path.write_text(json.dumps(broken))
            with self.assertRaisesRegex(ValueError, "187-record inventory"):
                ce_original_economy_bridge(records_path=path)
            broken = deepcopy(original)
            broken[0]["status"] = "UNVERIFIED"
            path.write_text(json.dumps(broken))
            with self.assertRaisesRegex(ValueError, "187-record inventory"):
                ce_original_economy_bridge(records_path=path)

        obs = json.loads(
            (ROOT / "games/ce/cpu-base-purchase-order-samples.json").read_text())
        with TemporaryDirectory() as temp:
            path = Path(temp) / "obs.json"
            damaged = deepcopy(obs)
            damaged["scenarios"].pop()
            path.write_text(json.dumps(damaged))
            with self.assertRaisesRegex(ValueError, "Five distinct"):
                ce_original_economy_bridge(observations_path=path)

    def test_invalid_checkpoint_time_grid_is_rejected(self):
        observed = json.loads(
            (ROOT / "games/ce/cpu-base-purchase-order-samples.json").read_text())
        with TemporaryDirectory() as temp:
            path = Path(temp) / "obs.json"
            modified = deepcopy(observed)
            case = modified["scenarios"][0]["checkpoints"]
            index = next(i for i, row in enumerate(case)
                         if row["elapsed_ms"] == 150018)
            case[index]["elapsed_ms"] += 1
            path.write_text(json.dumps(modified))
            with self.assertRaisesRegex(ValueError, "exact 33ms clock"):
                ce_original_economy_bridge(observations_path=path)

    def test_original_ce_source_evidence_contract_rejection(self):
        from balance import ce_original_bridge as module
        with patch.object(module, "MINED_SOURCE_PIN", "wrong-source-pin"):
            with self.assertRaisesRegex(ValueError, "source contract failed"):
                ce_original_economy_bridge()


if __name__ == "__main__":
    unittest.main()
