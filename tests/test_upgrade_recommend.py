"""Model unlock semantics and actual pinned TPT baseline-gated content proposals."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

from balance.experiments import configured_run
from balance.model import build_model, load_config
from balance.tpt_upgrade_recommend import tpt_original_upgrade_recommend
from balance.upgrade_recommend import recommend_unlock_upgrade

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "balance/examples/tpt-original-new-unlock-upgrade-targets.json"


class UpgradeUnlockRecommendationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config(ROOT / "balance/examples/tpt-p11-source-cache-buy-now.json")
        cls.spec = json.loads(FILE.read_text())
        cls.original = tpt_original_upgrade_recommend(cls.spec)

    def test_original_tpt_three_policy_ui_byte_evidence_passes(self):
        result = self.original
        self.assertEqual(set(result["original_policy_gate"]),
                         {"buy-now", "buy-at2", "no-p11"})
        self.assertEqual(result["original_policy_gate"]["buy-now"]["within_tolerance_count"], 4)
        self.assertEqual(result["original_policy_gate"]["buy-at2"]["within_tolerance_count"], 4)
        self.assertEqual(result["original_policy_gate"]["no-p11"]["within_tolerance_count"], 1)
        self.assertTrue(all(row["external_source_sha_verified"]
                            for row in result["original_policy_gate"].values()))
        self.assertFalse(result["original_game_reexecuted_with_new_content"])

    def test_existing_real_game_hypothetical_upgrade_is_recommended(self):
        result = self.original
        self.assertEqual(result["status"], "qualified_new_upgrade")
        self.assertEqual(result["candidate_count"], 12)
        self.assertGreater(result["qualified_candidate_count"], 0)
        selected = result["selected_upgrade"]
        self.assertTrue(selected["qualified"])
        self.assertEqual(set(selected["policies"]), {"buy-now", "buy-at2"})
        for name, record in selected["policies"].items():
            self.assertIsNotNone(record["unlock_seconds"])
            self.assertIsNotNone(record["purchase_seconds"])
            self.assertIsNotNone(record["modified_goal_seconds"])
            self.assertLessEqual(record["goal_relative_error"], Decimal("0.25"))
            self.assertLessEqual(record["unlock_seconds"], record["purchase_seconds"])
            self.assertEqual(record["baseline_goal_seconds"],
                             Decimal("10.05") if name == "buy-now" else Decimal("12.05"))
        self.assertFalse(result["original_runtime_verified_for_new_upgrade"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_action_level_gate_emits_unlock_before_purchase(self):
        config = deepcopy(self.config)
        config["milestones"] = {
            "p11-has-one": {"action": "p11", "action_level": 1}}
        config["actions"]["extra"] = {
            "cost": {"points": "1"}, "max_level": 1,
            "multiplier": {"points": "2"}, "requires": ["p11-has-one"]}
        config["simulation"]["policy"]["priority"] = ["p", "p11", "extra"]
        events = configured_run(config, record_samples=False)["events"]
        unlock = next(e["time"] for e in events if e["type"] == "milestone"
                      and e["id"] == "p11-has-one")
        purchase = next(e["time"] for e in events if e["type"] == "purchase"
                        and e["id"] == "extra")
        self.assertEqual(unlock, Decimal(0))
        self.assertGreaterEqual(purchase, unlock)

    def test_currency_gate_is_persistent_after_purchase(self):
        config = deepcopy(self.config)
        config["milestones"] = {"coins3": {"currency": "points", "threshold": "3"}}
        config["actions"]["extra"] = {
            "cost": {"points": "2"}, "max_level": 1,
            "multiplier": {"points": "2"}, "requires": ["coins3"]}
        config["simulation"]["policy"]["priority"] = ["p", "p11", "extra"]
        result = configured_run(config, record_samples=False)
        self.assertIn("coins3", result["milestones"])
        self.assertTrue(any(e["type"] == "purchase" and e["id"] == "extra"
                            for e in result["events"]))

    def test_invalid_action_level_and_unknown_producer_rejected(self):
        config = deepcopy(self.config)
        config["milestones"] = {"bad": {"action": "p11", "action_level": 2}}
        with self.assertRaisesRegex(ValueError, "unreachable action level"):
            build_model(config)
        config["milestones"] = {"bad": {"action": "other", "action_level": 1}}
        with self.assertRaisesRegex(ValueError, "Unknown milestone action"):
            build_model(config)
        config["milestones"] = {"bad": {"currency": "points", "threshold": "5",
                                        "action": "p11", "action_level": 1}}
        with self.assertRaisesRegex(ValueError, "exactly one state"):
            build_model(config)

    def test_no_qualified_upgrade_exports_none(self):
        spec = deepcopy(self.spec)
        spec["target_seconds"] = {"buy-now": "0.05", "buy-at2": "0.05"}
        spec["relative_tolerance"] = "0"
        report = recommend_unlock_upgrade(self.config, spec)
        self.assertEqual(report["status"], "no_qualified_new_upgrade")
        self.assertIsNone(report["selected_upgrade"])

    def test_budget_errors_and_invalid_candidates(self):
        with self.assertRaisesRegex(ValueError, "exceeds budget"):
            recommend_unlock_upgrade(self.config, self.spec, max_candidates=5)
        spec = deepcopy(self.spec)
        spec["unlock_candidates"] = [{"action": "unknown", "action_level": 1}]
        with self.assertRaisesRegex(ValueError, "Unknown unlock producer"):
            recommend_unlock_upgrade(self.config, spec)
        spec = deepcopy(self.spec)
        spec["multipliers"] = ["1"]
        with self.assertRaisesRegex(ValueError, "strictly greater"):
            recommend_unlock_upgrade(self.config, spec)

    def test_original_gate_fail_closed(self):
        from balance import tpt_upgrade_recommend as module
        real = module.compare_observations
        def wrong(config, reference, *, evidence_root):
            report = real(config, reference, evidence_root=evidence_root)
            report["time_mismatch_count"] = 1
            return report
        with patch.object(module, "compare_observations", side_effect=wrong):
            result = tpt_original_upgrade_recommend(self.spec)
        self.assertEqual(result["status"], "blocked_original_tpt_ui_baseline")
        self.assertEqual(result["candidate_count"], 0)
        self.assertIsNone(result["selected_upgrade"])


if __name__ == "__main__":
    main()
