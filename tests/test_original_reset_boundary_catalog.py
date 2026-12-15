import copy
import json
from pathlib import Path
import unittest
from importlib.util import module_from_spec,spec_from_file_location

ROOT=Path(__file__).resolve().parents[1]
INDEX=ROOT/"growth-models/original-reset-boundaries.json"
MODULE=ROOT/"growth-models/original_reset_boundary_catalog.py"
spec=spec_from_file_location("original_reset_catalog",MODULE)
module=module_from_spec(spec)
spec.loader.exec_module(module)


class OriginalResetBoundaryTests(unittest.TestCase):
    def fixture(self):
        return json.loads(INDEX.read_text(encoding="utf-8"))

    def test_pinned_tpt_ce_ad_fields(self):
        raw=self.fixture()
        initial=copy.deepcopy(raw)
        result=module.verify_original_reset_boundaries(raw)
        self.assertEqual(initial,raw)
        self.assertEqual(result["case_count"],11)
        self.assertEqual(result["source_game_count"],4)
        self.assertFalse(result["real_time_reset_timestamps_verified"])
        self.assertFalse(result["automatic_balance_ready"])
        cases={x["id"]:x for x in result["cases"]}
        cleared=next(x for x in cases["tpt-p-upgrades-cleared"]["fields"]
                     if x["field_path"]=="p.upgrades")
        saved=next(x for x in cases["tpt-p-upgrades-preserved"]["fields"]
                   if x["field_path"]=="p.upgrades")
        self.assertTrue(cleared["changed"])
        self.assertFalse(saved["changed"])
        self.assertFalse(cases["ce-quantum-underfunded"]["normal_play_reachability_verified"])

    def test_native_shark_same_time_prestige_and_shards(self):
        result=module.verify_original_reset_boundaries(self.fixture())
        shark=next(x for x in result["cases"] if x["game"]=="shark")
        fields={f["field_path"]:f for f in shark["fields"]}
        self.assertEqual(fields["seconds"]["before"],fields["seconds"]["after"])
        self.assertEqual(fields["prestigeShards"]["before"],"0")
        self.assertEqual(fields["prestigeShards"]["after"],"1")
        self.assertEqual(fields["prestigeTimes"]["before"],0)
        self.assertEqual(fields["prestigeTimes"]["after"],1)
        self.assertFalse(shark["normal_play_reachability_verified"])

    def test_tampering_source_sha_fails_closed(self):
        raw=self.fixture()
        raw["sources"]["ce"]["blob_sha"]="0"*40
        with self.assertRaisesRegex(ValueError,"SHA mismatch"):
            module.verify_original_reset_boundaries(raw)

    def test_tampered_before_or_after_fails_closed(self):
        raw=self.fixture()
        raw["cases"][0]["fields"][0]["expected_before"]=["unexpected"]
        with self.assertRaisesRegex(ValueError,"observation mismatch"):
            module.verify_original_reset_boundaries(raw)
        raw=self.fixture()
        raw["cases"][0]["fields"][0]["expected_after"]=["unexpected"]
        with self.assertRaisesRegex(ValueError,"observation mismatch"):
            module.verify_original_reset_boundaries(raw)

    def test_broad_claim_and_selector_rejected(self):
        raw=self.fixture()
        raw["full_original_reset_parity_verified"]=True
        with self.assertRaisesRegex(ValueError,"Unsupported whole-game"):
            module.verify_original_reset_boundaries(raw)
        raw=self.fixture()
        raw["cases"][0]["case_selector"]["condition"]="unobserved"
        with self.assertRaisesRegex(ValueError,"uniquely identify"):
            module.verify_original_reset_boundaries(raw)

    def test_workbench_is_readonly_and_reuses_verifier(self):
        from balance.original_reset_boundary_workbench import evaluate_original_reset_boundaries
        report=evaluate_original_reset_boundaries({})
        self.assertEqual(report["case_count"],11)
        for bad in ([],None,{"override_sha":"anything"}):
            with self.assertRaises(ValueError):
                evaluate_original_reset_boundaries(bad)

if __name__=="__main__":
    unittest.main()
