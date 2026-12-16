"""No cross-policy source timing claim without identical verified event field."""
from decimal import Decimal
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from balance import source_native_policy_contrasts as module

class CuratedSourcePolicyGoalContrastsTests(unittest.TestCase):
    def test_two_exact_same_event_policy_differences(self):
        r=module.compare_native_policy_goals({})
        self.assertEqual(r["source_catalog_observation_count"],25)
        self.assertEqual(r["compared_event_goal_count"],3)
        by_id={row["id"]:row for row in r["comparisons"]}
        shark=by_id["shark-p1-invest-or-save-second-prestige"]
        self.assertEqual(shark["policy_a_game_seconds"],Decimal("12774.3"))
        self.assertEqual(shark["policy_b_game_seconds"],Decimal("8492.9"))
        self.assertEqual(shark["b_minus_a_source_game_seconds"],Decimal("-4281.4"))
        self.assertEqual(shark["earlier_policy"],"b")
        self.assertEqual(shark["source_field_suffix"],["secondReset"])
        tpt=by_id["tpt-p11-purchase-policy-second-prestige"]
        self.assertEqual(tpt["policy_a_game_seconds"],Decimal("10.05"))
        self.assertEqual(tpt["policy_b_game_seconds"],Decimal("12.05"))
        self.assertEqual(tpt["b_minus_a_source_game_seconds"],Decimal("2.00"))
        self.assertEqual(tpt["earlier_policy"],"a")
        self.assertEqual(tpt["source_field_suffix"],["secondClickedAt"])
        ce=by_id["ce-program-policy-first-money"]
        self.assertEqual(ce["policy_a_game_seconds"],Decimal("1.023"))
        self.assertEqual(ce["policy_b_game_seconds"],Decimal("2.013"))
        self.assertEqual(ce["b_minus_a_source_game_seconds"],Decimal("0.990"))
        self.assertEqual(ce["source_field_suffix"],["firstMoneyPositive"])
        self.assertTrue(r["source_manifest_and_fixture_revalidated"])
        self.assertFalse(r["original_full_game_parity_verified"])
        self.assertFalse(r["human_elapsed_playtime_predicted"])
        self.assertFalse(r["automatic_balance_ready"])

    def test_reject_different_event_semantics_even_on_same_source_clock(self):
        manifest=json.loads(module.INDEX.read_text(encoding="utf-8"))
        manifest["comparisons"][1]["policy_b_event_id"]="tpt-buy-at2-p11"
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"contrasts.json"
            path.write_text(json.dumps(manifest),encoding="utf-8")
            with patch.object(module,"INDEX",path):
                with self.assertRaisesRegex(ValueError,"Same underlying"):
                    module.compare_native_policy_goals({})

    def test_no_unsupported_adhoc_facts(self):
        for invalid in ([],{"game":"ce"},{"guess_first_tpt_purchase_time":1}):
            with self.assertRaises(ValueError):
                module.compare_native_policy_goals(invalid)


if __name__=="__main__":
    unittest.main()
