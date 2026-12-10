import unittest

from tools.design_readiness_audit import analyze, automatic_balance_eligible, classify


class DesignReadinessAuditTest(unittest.TestCase):
    def test_source_verified_not_automatically_balance_ready(self):
        record = {"kind": "upgrade", "status": "VERIFIED",
                  "data": {"scope": "static_constant_only"}}
        self.assertEqual(classify(record), "pinned_static_only")
        self.assertFalse(automatic_balance_eligible(record))

    def test_nonfinite_engine_output_is_excluded(self):
        record = {"kind": "upgrade", "status": "VERIFIED",
                  "data": {"scope": "runtime_registry_cost_snapshot",
                           "finite_source_value": False, "numeric_simulation_ready": False}}
        self.assertEqual(classify(record), "nonfinite_runtime_cost")
        self.assertFalse(automatic_balance_eligible(record))

    def test_formula_sample_evidence_is_not_full_simulation_contract(self):
        record = {"kind": "formula", "status": "VERIFIED",
                  "data": {"verification": {"command": "test"}}}
        self.assertEqual(classify(record), "formula_with_test_evidence")
        self.assertFalse(automatic_balance_eligible(record))

    def test_eligibility_requires_all_explicit_gates(self):
        record = {"status": "VERIFIED",
                  "data": {"numeric_simulation_ready": True, "runtime_effect_verified": True,
                           "unlock_verified": True}}
        self.assertTrue(automatic_balance_eligible(record))
        record["data"]["unlock_verified"] = False
        self.assertFalse(automatic_balance_eligible(record))

    def test_six_game_audit_known_manifest_counts(self):
        data = analyze()
        self.assertEqual({g: s["records"] for g, s in data.items()},
                         {"ce": 187, "tpt": 543, "dd": 710,
                          "shark": 126, "imr": 962, "ad": 21})
        self.assertEqual(sum(s["records"] for s in data.values()), 2549)
        self.assertEqual(data["imr"]["categories"]["nonfinite_runtime_cost"], 368)
        self.assertEqual(sum(s["automatic_balance_eligible"] for s in data.values()), 0)


if __name__ == "__main__":
    unittest.main()
