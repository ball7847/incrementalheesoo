import copy
import json
from pathlib import Path
import unittest
from balance.structural_web_app import evaluate_request,EXAMPLES,encode,ROOT

class StructuralWebAppTests(unittest.TestCase):
    def test_all_modes_execute_without_approval(self):
        for mode,name in EXAMPLES.items():
            with self.subTest(mode=mode):
                spec=json.loads((ROOT/"balance/examples"/name).read_text(encoding="utf-8"))
                before=copy.deepcopy(spec)
                result=evaluate_request({"mode":mode,"specification":spec})
                self.assertEqual(before,spec)
                self.assertFalse(result["automatic_balance_ready"])
                self.assertFalse(result["original_game_parity_verified"])
                self.assertFalse(result["user_game_changes_applied"])
                self.assertIsInstance(json.dumps(result,default=encode),str)

    def test_automation_interval_tuning_exposes_qualified_first_execution(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["automation_interval_tuning"]).read_text(encoding="utf-8"))
        out=evaluate_request({"mode":"automation_interval_tuning","specification":spec})
        self.assertEqual(out["result"]["recommended_id"],"interval_2")
        self.assertFalse(out["result"]["source_clock_mapping_performed"])
        self.assertFalse(out["user_game_changes_applied"])

    def test_multistage_growth_design_three_layers_without_applying(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["multistage_tuning"]).read_text(encoding="utf-8"))
        out=evaluate_request({"mode":"multistage_tuning","specification":spec})
        self.assertEqual(out["result"]["recommended_id"],"stage_2_1_1")
        self.assertEqual(out["result"]["grid_combinations_including_baseline"],8)
        self.assertFalse(out["result"]["applied"])
        self.assertFalse(out["user_game_changes_applied"])

    def test_unified_design_brief_presents_all_strategies_without_applying(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["design_brief"]).read_text(encoding="utf-8"))
        out=evaluate_request({"mode":"design_brief","specification":spec})
        self.assertEqual(out["result"]["recommended_id"],"joint_2_1")
        self.assertEqual(out["result"]["candidate_count_including_baseline"],4)
        self.assertFalse(out["user_game_changes_applied"])
        self.assertFalse(out["result"]["real_world_timing_verified"])

    def test_joint_goals_require_rate_and_gate_without_applying(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["goal_joint_tuning"]).read_text(encoding="utf-8"))
        out=evaluate_request({"mode":"goal_joint_tuning","specification":spec})
        self.assertEqual(out["result"]["recommended_id"],"joint_2_1")
        self.assertFalse(out["result"]["applied"])
        self.assertFalse(out["user_game_changes_applied"])

    def test_goal_gate_tuning_is_bounded_and_read_only(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["goal_gate_tuning"]).read_text(encoding="utf-8"))
        out=evaluate_request({"mode":"goal_gate_tuning","specification":spec})
        self.assertEqual(out["result"]["recommended_id"],"gate_variant_1")
        self.assertFalse(out["result"]["applied"])
        self.assertFalse(out["user_game_changes_applied"])

    def test_goal_rate_tuning_is_read_only_and_targeted(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["goal_rate_tuning"]).read_text(encoding="utf-8"))
        out=evaluate_request({"mode":"goal_rate_tuning","specification":spec})
        self.assertEqual(out["result"]["recommended_id"],"rate_variant_3")
        self.assertFalse(out["result"]["applied"])
        self.assertFalse(out["automatic_balance_ready"])

    def test_progression_and_goal_explain_render_contract(self):
        for mode in ("progression","explain"):
            spec=json.loads((ROOT/"balance/examples"/EXAMPLES[mode]).read_text(encoding="utf-8"))
            row=evaluate_request({"mode":mode,"specification":spec})
            self.assertFalse(row["automatic_balance_ready"])
            if mode=="progression":
                self.assertIn("automations",row["result"])
                self.assertIn("resets",row["result"])
            else:
                self.assertIn("candidate_explanations",row["result"])
                self.assertFalse(row["result"]["original_game_parity_verified"])

    def test_new_content_proposal_modes_never_modify_user_game(self):
        for mode in ("automation_concepts","layer_concepts"):
            spec=json.loads((ROOT/"balance/examples"/EXAMPLES[mode]).read_text(encoding="utf-8"))
            result=evaluate_request({"mode":mode,"specification":spec})
            self.assertFalse(result["user_game_changes_applied"])
            self.assertFalse(result["original_game_parity_verified"])
            self.assertIsNotNone(result["result"]["portfolio_result"]["recommended_id"])

    def test_prestige_and_export_package_modes(self):
        for mode in ("prestige_curves","export_package"):
            spec=json.loads((ROOT/"balance/examples"/EXAMPLES[mode]).read_text(encoding="utf-8"))
            out=evaluate_request({"mode":mode,"specification":spec})
            self.assertFalse(out["user_game_changes_applied"])
            self.assertFalse(out["original_game_parity_verified"])
            if mode=="export_package":
                self.assertEqual(out["result"]["status"],"qualified_synthetic_design_export")
                self.assertFalse(out["result"]["package"]["new_content_user_approved"])
            else:
                self.assertIsNotNone(out["result"]["portfolio_result"]["recommended_id"])

    def test_full_horizon_http_budget_rejects_unbounded_work(self):
        sample=json.loads((ROOT/"balance/examples"/EXAMPLES["full_parity"]).read_text(encoding="utf-8"))
        before=copy.deepcopy(sample)
        sample["scenario"]["duration"]="200010"
        sample["scenario"]["step"]="10"
        with self.assertRaisesRegex(ValueError,"20000 ticks"):
            evaluate_request({"mode":"full_parity","specification":sample})
        self.assertEqual(before["scenario"]["step"],"10")
        sample["scenario"]["step"]="0"
        with self.assertRaises(ValueError):
            evaluate_request({"mode":"full_parity","specification":sample})

    def test_rate_recovery_does_not_claim_original_game(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["rate_recovery"]).read_text(encoding="utf-8"))
        report=evaluate_request({"mode":"rate_recovery","specification":spec})
        self.assertFalse(report["original_game_parity_verified"])
        self.assertFalse(report["result"]["realized_credit_rate_recovery_verified"])
        self.assertIn("censored_by_next_reset",
                      [x["outcome"] for c in report["result"]["candidate_results"]
                       for x in c["rows"]])

    def test_source_clock_compatibility_matrix_preserves_unknowns(self):
        out=evaluate_request({"mode":"source_auto_compatibility","specification":{}})
        self.assertEqual(out["result"]["source_rule_count"],33)
        self.assertEqual(out["result"]["complete_generic_rule_mappings_verified"],0)
        self.assertFalse(out["user_game_changes_applied"])

    def test_source_same_event_policy_contrasts_are_sha_verified(self):
        out=evaluate_request({"mode":"source_policy_contrasts","specification":{}})
        self.assertEqual(out["result"]["compared_event_goal_count"],3)
        self.assertFalse(out["result"]["optimal_policy_verified"])
        self.assertFalse(out["user_game_changes_applied"])

    def test_source_anchored_candidate_comparison_is_read_only(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["source_design_audit"]).read_text(encoding="utf-8"))
        out=evaluate_request({"mode":"source_design_audit","specification":spec})
        self.assertEqual(out["result"]["synthetic_goal_recommended_id"],"joint")
        self.assertEqual(out["result"]["nearest_reference_shape_id_not_recommendation"],"gate_only")
        self.assertFalse(out["result"]["source_timestamps_used_as_synthetic_targets"])
        self.assertFalse(out["user_game_changes_applied"])

    def test_native_source_timeline_and_relative_ratio_are_read_only(self):
        timeline=evaluate_request({"mode":"source_timelines","specification":{}})
        self.assertEqual(timeline["result"]["source_observation_count"],25)
        self.assertEqual(timeline["result"]["same_clock_adjacent_interval_count"],10)
        self.assertFalse(timeline["user_game_changes_applied"])
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["source_relative"]).read_text(encoding="utf-8"))
        compared=evaluate_request({"mode":"source_relative","specification":spec})
        self.assertEqual(compared["result"]["source_relative_interval_to_first"],
                         {"numerator":436,"denominator":165})
        self.assertFalse(compared["result"]["same_clock_assumed"])
        self.assertFalse(compared["original_game_parity_verified"])

    def test_evidence_gap_matrix_is_source_verified_read_only(self):
        result=evaluate_request({"mode":"source_gaps","specification":{}})
        self.assertEqual(result["result"]["source_game_count"],6)
        self.assertEqual(result["result"]["automation_source_declaration_count"],33)
        self.assertFalse(result["result"]["original_full_game_parity_verified"])
        with self.assertRaises(ValueError):
            evaluate_request({"mode":"source_gaps","specification":{"overwrite":True}})

    def test_unknown_modes_and_extra_fields_rejected(self):
        for value in ({},{"mode":"bad","specification":{}},
                      {"mode":"grid","specification":{},"inject":1}):
            with self.assertRaises(ValueError):
                evaluate_request(value)

    def test_static_dependency_mode_is_warning_only(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["dependencies"]).read_text(encoding="utf-8"))
        out=evaluate_request({"mode":"dependencies","specification":spec})
        self.assertEqual(len(out["result"]["cycles"]),1)
        self.assertFalse(out["result"]["automatic_balance_ready"])
        self.assertFalse(out["result"]["actual_timing_observed"])

    def test_checkpoint_mode_does_not_invent_exact_times(self):
        example=json.loads((ROOT/"balance/examples"/EXAMPLES["checkpoint_windows"]).read_text(encoding="utf-8"))
        result=evaluate_request({"mode":"checkpoint_windows","specification":example})
        self.assertFalse(result["user_game_changes_applied"])
        self.assertFalse(result["result"]["actual_purchase_timestamp_reconstructed"])
        self.assertEqual(result["result"]["time_axis"],"wall_elapsed_seconds")

    def test_same_clock_sparse_comparison_does_not_claim_parity(self):
        spec=json.loads((ROOT/"balance/examples"/EXAMPLES["compare_sparse_windows"]).read_text(encoding="utf-8"))
        result=evaluate_request({"mode":"compare_sparse_windows","specification":spec})
        self.assertEqual(result["result"]["within_observed_interval_count"],3)
        self.assertFalse(result["result"]["source_game_parity_verified"])
        self.assertFalse(result["user_game_changes_applied"])

    def test_integrated_design_review_and_sparse_portfolio_are_unapproved(self):
        for mode in ("review_design","sparse_portfolio"):
            spec=json.loads((ROOT/"balance/examples"/EXAMPLES[mode]).read_text(encoding="utf-8"))
            out=evaluate_request({"mode":mode,"specification":spec})
            self.assertFalse(out["automatic_balance_ready"])
            self.assertFalse(out["original_game_parity_verified"])
            if mode=="review_design":
                self.assertTrue(out["result"]["replay_audit"]["matched"])
                self.assertFalse(out["result"]["user_approved"])
            else:
                self.assertFalse(out["result"]["event_midpoints_invented"])

    def test_reset_recovery_is_visible_in_local_ui(self):
        script=(ROOT/"web/structural-workbench/app.js").read_text(encoding="utf-8")
        self.assertIn("액션 레벨 복구/검열",script)
        self.assertIn("recovery_duration_game_seconds",script)

    def test_timeline_is_static_and_uses_text_content(self):
        page=(ROOT/"web/structural-workbench/index.html").read_text(encoding="utf-8")
        script=(ROOT/"web/structural-workbench/app.js").read_text(encoding="utf-8")
        self.assertIn('id="timeline"',page)
        self.assertIn('function renderTimeline(mode,result)',script)
        self.assertIn('textContent=event.type',script)
        self.assertNotIn("innerHTML",script)

    def test_static_assets_are_locally_served(self):
        for f in ("index.html","style.css","app.js"):
            self.assertTrue((ROOT/"web/structural-workbench"/f).is_file())
