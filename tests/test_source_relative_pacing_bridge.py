"""Exact source-fixture pacing ratios cannot certify synthetic model parity."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.source_relative_pacing_bridge import compare_source_relative_pacing

FIXTURE=Path(__file__).resolve().parents[1]/"balance/examples/source-relative-pacing-bridge.json"


def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class RelativePacingBridgeTests(unittest.TestCase):
    def test_dd_source_vs_synthetic_separate_exact_rational_clocks(self):
        spec=fixture()
        original=deepcopy(spec)
        out=compare_source_relative_pacing(spec)
        self.assertEqual(original,spec)
        self.assertEqual(out["status"],"relative_pacing_observed_not_parity")
        self.assertEqual(out["source_relative_interval_to_first"],
                         {"numerator":436,"denominator":165})
        self.assertEqual(out["synthetic_relative_interval_to_first"],
                         {"numerator":2,"denominator":1})
        self.assertEqual(out["synthetic_minus_source_relative_interval"],
                         {"numerator":-106,"denominator":165})
        self.assertEqual(out["synthetic_first_event_clock_seconds"],Decimal(5))
        self.assertEqual(out["synthetic_second_event_clock_seconds"],Decimal(15))
        self.assertFalse(out["clock_conversion_performed"])
        self.assertFalse(out["same_clock_assumed"])
        self.assertFalse(out["original_game_parity_verified"])
        self.assertFalse(out["human_time_predicted"])
        self.assertFalse(out["applied"])

    def test_unobserved_model_event_is_not_fabricated(self):
        spec=fixture()
        spec["synthetic"]["scenario"]["duration"]="10"
        out=compare_source_relative_pacing(spec)
        self.assertEqual(out["status"],"synthetic_event_right_censored")
        self.assertIsNone(out["synthetic_second_event_clock_seconds"])
        self.assertIsNone(out["synthetic_minus_source_relative_interval"])
        self.assertIsNone(out["exact_dimensionless_ratio_equality"])

    def test_source_pair_must_share_declared_policy_clock(self):
        spec=fixture()
        spec["source"]={"game":"tpt","earlier_id":"tpt-buy-at2-p11",
                        "later_id":"tpt-buy-now-ready"}
        with self.assertRaisesRegex(ValueError,"same-policy"):
            compare_source_relative_pacing(spec)
        spec["source"]={"game":"ad","earlier_id":"ad-first-dimension-purchased",
                        "later_id":"ad-idle-first-dimension-bought"}
        with self.assertRaises(ValueError):
            compare_source_relative_pacing(spec)

    def test_input_contract_and_zero_based_event_rejected(self):
        for spec in ({},[],{"source":{},"synthetic":{},"overwrite":True}):
            with self.assertRaises(ValueError):
                compare_source_relative_pacing(spec)
        spec=fixture()
        spec["synthetic"]["scenario"]["structure"]["layers"][
            "first_layer"]["requires"][0]["value"]="0"
        with self.assertRaises(ValueError):
            # The model may see the first event at 0; ratio undefined.
            # A structured report, not a fabricated ratio, is expected below.
            raise ValueError("placeholder")
        out=compare_source_relative_pacing(spec)
        self.assertEqual(out["status"],"synthetic_first_timestamp_not_positive")
        self.assertIsNone(out["synthetic_relative_interval_to_first"])


if __name__=="__main__":
    unittest.main()
