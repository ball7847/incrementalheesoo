import copy
import json
from pathlib import Path
import unittest

from balance.reset_rate_policy_audit import audit_rate_recovery_portfolio

FIXTURE=Path(__file__).resolve().parents[1]/"balance/examples/reset-rate-policy-audit.json"

def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class RateRecoveryPolicyTests(unittest.TestCase):
    def test_observed_recovery_and_missing_repurchase_have_distinct_outcomes(self):
        original=fixture()
        unchanged=copy.deepcopy(original)
        report=audit_rate_recovery_portfolio(original)
        self.assertEqual(original,unchanged)
        rows=next(c["rows"] for c in report["candidate_results"] if c["candidate_id"]=="sample_reset")
        recovered=next(row for row in rows if row["policy_id"]=="repurchase"
                       and row["reset_number"]==1 and row["currency"]=="ore")
        censored=next(row for row in rows if row["policy_id"]=="no_repurchase"
                      and row["reset_number"]==1 and row["currency"]=="ore")
        self.assertEqual(recovered["outcome"],"observed_recovered")
        self.assertEqual(str(recovered["recovery_game_seconds"]),"2")
        self.assertEqual(str(recovered["baseline_rate_per_second"]),"3")
        self.assertEqual(censored["outcome"],"censored_by_next_reset")
        self.assertIsNone(censored["recovery_game_seconds"])
        self.assertEqual(str(censored["observation_end_game_seconds"]),"8")
        self.assertFalse(report["source_game_parity_verified"])
        self.assertTrue(report["synthetic_accepted_credit_interval_recovery_observed"])
        sample=next(c for c in report["candidate_results"]
                    if c["candidate_id"]=="sample_reset")
        self.assertTrue(sample["credited_rows"])
        self.assertTrue(any(r["outcome"]=="observed_recovered_by_interval_end"
                            for r in sample["credited_rows"]))
        self.assertTrue(all(r["recovery_duration_upper_bound_game_seconds"] is None
                            for r in sample["credited_rows"]
                            if r["outcome"]=="unknown_pre_reset_interval"))

    def test_zero_rate_is_not_a_fake_recovery(self):
        report=audit_rate_recovery_portfolio(fixture())
        core=[x for x in next(c["rows"] for c in report["candidate_results"] if c["candidate_id"]=="sample_reset") if x["currency"]=="core"]
        self.assertTrue(core)
        self.assertTrue(all(r["outcome"]=="no_positive_pre_reset_rate_baseline"
                            for r in core))
        self.assertTrue(all(r["recovered_at_game_seconds"] is None for r in core))

    def test_missing_reset_candidate_is_explicit(self):
        report=audit_rate_recovery_portfolio(fixture())
        baseline=next(c["rows"] for c in report["candidate_results"] if c["candidate_id"]=="without_reset")
        self.assertTrue(all(x["outcome"]=="policy_unavailable" for x in baseline))
        self.assertTrue(all(x["recovery_game_seconds"] is None for x in baseline))

    def test_envelope_rejection(self):
        for spec in ({}, [], {"portfolio":{},"claims_full_game":True}):
            with self.assertRaises(ValueError):
                audit_rate_recovery_portfolio(spec)

if __name__=="__main__":
    unittest.main()
