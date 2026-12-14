"""Original source preproduction eligibility cache versus default balance accounting."""
from decimal import Decimal
import importlib.util
from pathlib import Path
import unittest

from balance.experiments import configured_run
from balance.model import load_config
from balance.observations import compare_observations

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "growth-models/tpt_to_balance_observations.py"
spec = importlib.util.spec_from_file_location("tpt_adapter", ADAPTER)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


def economy(policy, mode):
    stem = "tpt-p11-source-cache" if mode == "source_preproduction_cache" else "tpt-p11-surrogate"
    return load_config(ROOT / f"balance/examples/{stem}-{policy}.json")


class SourceCachedPrestigeGateTests(unittest.TestCase):
    def test_cached_source_order_aligns_observed_vue_ui_event_clock(self):
        for policy, when in (("buy-now", Decimal("10.05")),
                             ("buy-at2", Decimal("12.05"))):
            with self.subTest(policy=policy):
                baseline = compare_observations(economy(policy, "current_balance"), adapter.reference_for(policy))
                self.assertEqual(baseline["time_mismatch_count"], 2)
                cached = compare_observations(economy(policy, "source_preproduction_cache"),
                                              adapter.reference_for(policy))
                self.assertEqual(cached["within_tolerance_count"], 4)
                self.assertEqual(cached["time_mismatch_count"], 0)
                self.assertEqual(cached["model_missing_count"], 0)
                self.assertTrue(cached["all_observed_rows_within_tolerance"])
                self.assertEqual(cached["rows"][2]["model_seconds"], when)
                self.assertEqual(cached["rows"][3]["model_seconds"], when)
                self.assertFalse(cached["original_runtime_verified"])
                self.assertFalse(cached["automatic_balance_ready"])

    def test_no_p11_stays_censored_and_initial_prestige_occurs_at_zero(self):
        cached = compare_observations(economy("no-p11", "source_preproduction_cache"),
                                      adapter.reference_for("no-p11"))
        self.assertEqual(cached["within_tolerance_count"], 1)
        self.assertEqual(cached["censor_conflict_count"], 0)
        self.assertEqual(cached["rows"][0]["model_seconds"], Decimal(0))
        self.assertTrue(all(row["outcome"] == "censor_compatible_unverified"
                            for row in cached["rows"][1:]))

    def test_cached_mode_default_is_opt_in_and_explicit(self):
        standard = configured_run(economy("buy-now", "current_balance"), record_samples=False)
        cached = configured_run(economy("buy-now", "source_preproduction_cache"), record_samples=False)
        self.assertEqual(standard["prestige_gate_mode"], "current_balance")
        self.assertEqual(cached["prestige_gate_mode"], "source_preproduction_cache")
        self.assertEqual([e["time"] for e in standard["events"] if e["type"] == "prestige"][:2],
                         [Decimal(0), Decimal("10")])
        self.assertEqual([e["time"] for e in cached["events"] if e["type"] == "prestige"][:2],
                         [Decimal(0), Decimal("10.05")])

    def test_delayed_purchase_does_not_delay_prestige_tick_check(self):
        raw = economy("buy-at2", "source_preproduction_cache")
        self.assertEqual(raw["simulation"]["policy"]["mode"], "priority")
        self.assertEqual(raw["simulation"]["policy"]["action_earliest_at"], {"p11": "2"})
        result = configured_run(raw, record_samples=False)
        purchases = [event["time"] for event in result["events"]
                     if event["type"] == "purchase" and event["id"] == "p11"]
        self.assertEqual(purchases, [Decimal(2)])
        resets = [event["time"] for event in result["events"]
                  if event["type"] == "prestige" and event["id"] == "p"]
        self.assertEqual(resets[:2], [Decimal(0), Decimal("12.05")])

    def test_purchase_delay_rejects_unknown_or_outside_horizon(self):
        for starts in ({"not-p11": "2"}, {"p11": "-1"}, {"p11": "26"}):
            raw = economy("buy-at2", "source_preproduction_cache")
            raw["simulation"]["policy"]["action_earliest_at"] = starts
            with self.subTest(starts=starts), self.assertRaises(ValueError):
                configured_run(raw, record_samples=False)

    def test_unknown_mode_rejected(self):
        raw = economy("buy-now", "current_balance")
        raw["simulation"]["prestige_gate_mode"] = "fake-delay"
        with self.assertRaisesRegex(ValueError, "Unknown Prestige gate mode"):
            configured_run(raw, record_samples=False)


if __name__ == "__main__":
    unittest.main()
