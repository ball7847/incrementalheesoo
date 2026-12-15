"""Model unlock semantics and actual pinned TPT baseline-gated content proposals."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

from balance.experiments import configured_run
from balance.model import build_model, load_config
from balance.reporting import dependency_graph
from balance.tpt_upgrade_recommend import tpt_original_upgrade_recommend
from balance.upgrade_recommend import recommend_unlock_upgrade, materialize_selected_new_upgrade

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
        graph = dependency_graph(config)
        self.assertIn("level >= 1", graph)
        self.assertNotIn("null", graph)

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

    def test_explicit_policy_unlock_and_purchase_time_target_windows(self):
        # Constrain candidate selection by the actually measured timing
        # of one known-qualified candidate, not by a made-up unlock timestamp.
        qualified = self.original["selected_upgrade"]
        spec = deepcopy(self.spec)
        spec["unlock_target_seconds"] = {
            name: str(row["unlock_seconds"])
            for name, row in qualified["policies"].items()}
        spec["purchase_target_seconds"] = {
            name: str(row["purchase_seconds"])
            for name, row in qualified["policies"].items()}
        constrained = recommend_unlock_upgrade(self.config, spec)
        self.assertGreater(constrained["qualified_candidate_count"], 0)
        for policy in constrained["selected_upgrade"]["policies"].values():
            self.assertTrue(policy["timing_constraint_results"]["unlock_target_seconds"]["within_window"])
            self.assertTrue(policy["timing_constraint_results"]["purchase_target_seconds"]["within_window"])
        spec["unlock_target_seconds"] = {"buy-now": "25", "buy-at2": "25"}
        spec["relative_tolerance"] = "0"
        blocked = recommend_unlock_upgrade(self.config, spec)
        self.assertEqual(blocked["status"], "no_qualified_new_upgrade")
        self.assertIsNone(blocked["selected_upgrade"])
        # TPT fresh Points=10, hence holding 2 Points unlocks at t=0.
        # Purchase still takes positive time because first P resets Points.
        spec = deepcopy(self.spec)
        spec["purchase_target_seconds"] = {"buy-now": "0", "buy-at2": "0"}
        zero_only = recommend_unlock_upgrade(self.config, spec)
        self.assertEqual(zero_only["status"], "no_qualified_new_upgrade")
        self.assertTrue(all(not candidate["qualified"]
                            for candidate in zero_only["candidate_rankings"]))
        # A threshold below the initial 10 Points is immediately unlocked.
        for candidate in zero_only["candidate_rankings"]:
            if candidate["unlock_condition"] == {
                    "currency": "points", "threshold": Decimal(2)}:
                self.assertEqual(candidate["policies"]["buy-now"]["unlock_seconds"],
                                 Decimal(0))

    def test_existing_game_purchase_displacement_is_reported_per_action(self):
        selected = self.original["selected_upgrade"]
        for policy in selected["policies"].values():
            impacts = policy["existing_action_purchase_impact"]
            self.assertEqual(set(impacts), set(self.config["actions"]))
            for action, item in impacts.items():
                self.assertEqual(item["count_delta"],
                                 item["after_count"] - item["before_count"])
            self.assertTrue(set(policy["displaced_existing_action_ids"]) <= set(impacts))

    def test_materialize_only_qualified_and_run_modified_policy(self):
        proposed = materialize_selected_new_upgrade(
            self.config, self.original["selected_upgrade"])
        self.assertIn("__proposed_upgrade", proposed["actions"])
        self.assertIn("__proposed_unlock", proposed["milestones"])
        self.assertEqual(proposed["simulation"]["policy"]["priority"][-1],
                         "__proposed_upgrade")
        self.assertNotIn("__proposed_upgrade", self.config["actions"])
        events = configured_run(proposed, record_samples=False)["events"]
        self.assertTrue(any(event["id"] == "__proposed_upgrade"
                            and event["type"] == "purchase" for event in events))
        with self.assertRaisesRegex(ValueError, "Only a qualified"):
            materialize_selected_new_upgrade(self.config, {"qualified": False})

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

    def test_automatically_choose_specific_producer_effect_target(self):
        spec = deepcopy(self.spec)
        spec["effect_mode"] = "targeted_only"
        spec["producer_targets"] = ["p11"]
        outcome = tpt_original_upgrade_recommend(spec)
        self.assertEqual(outcome["candidate_count"], 12)
        self.assertEqual(outcome["status"], "qualified_new_upgrade")
        chosen = outcome["selected_upgrade"]
        self.assertEqual(chosen["effect"]["target_producer"], "p11")
        self.assertEqual(outcome["effect_modes_evaluated"], ["producer:p11"])
        for name, times in chosen["policies"].items():
            self.assertIsNotNone(times["unlock_seconds"])
            self.assertIsNotNone(times["purchase_seconds"])
            self.assertTrue(times["within_window"])
        materialized = materialize_selected_new_upgrade(self.config, chosen)
        boost = materialized["actions"]["__proposed_upgrade"]
        self.assertIn("boost_actions", boost)
        self.assertEqual(set(boost["boost_actions"]), {"p11"})
        self.assertNotIn("multiplier", boost)
        configured_run(materialized, record_samples=False)

    def test_targeted_producer_requires_compatible_existing_producer(self):
        spec = deepcopy(self.spec)
        spec["effect_mode"] = "targeted_only"
        spec["producer_targets"] = ["absent"]
        with self.assertRaisesRegex(ValueError, "incompatible producer"):
            recommend_unlock_upgrade(self.config, spec)
        spec["producer_targets"] = []
        with self.assertRaisesRegex(ValueError, "needs producer targets"):
            recommend_unlock_upgrade(self.config, spec)
        spec["effect_mode"] = "bogus"
        with self.assertRaisesRegex(ValueError, "Unknown upgrade effect mode"):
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
