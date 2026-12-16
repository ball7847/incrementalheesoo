import copy
import unittest
from unittest.mock import patch

from balance.source_evidence_gap_inventory import audit_source_evidence_gaps


class SourceEvidenceGapInventoryTests(unittest.TestCase):
    def test_all_six_games_verified_from_three_pinned_catalogs(self):
        raw={}
        original=copy.deepcopy(raw)
        result=audit_source_evidence_gaps(raw)
        self.assertEqual(raw,original)
        self.assertEqual(result["source_game_count"],6)
        self.assertEqual(result["verified_checkpoint_observation_count"],22)
        self.assertEqual(result["automation_source_declaration_count"],33)
        self.assertEqual(result["source_reset_before_after_case_count"],11)
        self.assertTrue(result["source_files_revalidated_on_each_request"])
        self.assertFalse(result["source_clock_conversion_performed"])
        self.assertFalse(result["original_full_game_parity_verified"])
        self.assertFalse(result["any_native_first_automation_execution_time_verified"])
        self.assertEqual({row["game"] for row in result["games"]},
                         {"shark","tpt","dd","imr","ce","ad"})

    def test_provenance_does_not_equate_source_injection_to_browser(self):
        report=audit_source_evidence_gaps({})
        shark=next(x for x in report["games"] if x["game"]=="shark")
        self.assertEqual(shark["actual_chromium_dom_reset_cases"],1)
        self.assertEqual(shark["injected_source_reset_cases"],0)
        for other in (x for x in report["games"] if x["game"]!="shark"):
            self.assertEqual(other["actual_chromium_dom_reset_cases"],0)
        self.assertEqual(sum(x["source_reset_before_after_cases"] for x in report["games"]),11)

    def test_uncovered_catalog_does_not_prove_game_lacks_automation(self):
        report=audit_source_evidence_gaps({})
        for name in ("tpt","imr","ad"):
            row=next(x for x in report["games"] if x["game"]==name)
            self.assertEqual(row["source_automation_declaration_count"],0)
            self.assertIn("source_automation_rule_fixture_for_this_comparison",
                          row["open_evidence_gaps"])
            self.assertIn("first_automation_unlock_acquisition_activation_execution_from_source_play",
                          row["open_evidence_gaps"])

    def test_tampered_pinned_source_cannot_silently_report_coverage(self):
        with patch("balance.source_evidence_gap_inventory.evaluate_source_checkpoint_catalog",
                   side_effect=ValueError("Source blob SHA differs")):
            with self.assertRaisesRegex(ValueError,"SHA differs"):
                audit_source_evidence_gaps({})

    def test_lineage_matches_verified_aggregate_counts(self):
        report=audit_source_evidence_gaps({})
        for row in report["games"]:
            refs=row["evidence_references"]
            self.assertEqual(len(refs["representative_checkpoints"]),
                             row["verified_representative_checkpoint_count"])
            self.assertEqual(len(refs["automation_source_rules"]),
                             row["source_automation_declaration_count"])
            self.assertTrue(all(x["source_file"] and x["source_blob_sha"]
                                for x in refs["automation_source_rules"]))
            self.assertEqual(len(refs["reset_boundary_cases"]),
                             row["source_reset_before_after_cases"])
            for category in ("representative_checkpoints", "reset_boundary_cases"):
                self.assertTrue(all(x["source_file"] and x["source_blob_sha"]
                                    for x in refs[category]))

    def test_custom_input_rejected(self):
        for bad in (None,[],{"pretend_verified":True}):
            with self.assertRaises(ValueError):
                audit_source_evidence_gaps(bad)

if __name__=="__main__":
    unittest.main()
