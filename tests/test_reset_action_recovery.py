from decimal import Decimal
import unittest
from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.reset_action_recovery import summarize_action_recovery

def example(manual, resets):
    economy=build_model({"currencies":{"ore":{"rate":"2"},
                                       "core":{"rate":"0"}},
                         "actions":{"drill":{"cost":{"ore":"2"},"max_level":2}}})
    structure=build_structure({"resets":{"r":{
        "requires":[{"type":"currency_at_least","id":"ore","value":"2"}],
        "reset_currencies":["ore"],"reset_actions":["drill"],
        "reward_currency":"core","reward_amount":"1"
    }}},currencies=["ore","core"],actions=["drill"])
    return run_automation_lifecycle(economy,structure,"12","1",accelerated=True,
        manual_action_schedule=[{"time":str(t),"id":"drill"} for t in manual],
        reset_schedule=[{"time":str(t),"id":"r"} for t in resets])


class ResetActionRecoveryTests(unittest.TestCase):
    def test_reacquires_original_action_level(self):
        result=example([1,2,4,5],[3,7])
        first=result["post_reset_action_recovery"][0]["actions"][0]
        self.assertEqual(first["before_level"],2)
        self.assertEqual(first["immediate_after_level"],0)
        self.assertEqual(first["status"],"recovered_by_purchase")
        self.assertEqual(first["recovered_at_game_seconds"],Decimal(5))
        self.assertEqual(first["recovery_duration_game_seconds"],Decimal(2))
        self.assertTrue(result["currency_conservation"]["all_balanced"])

    def test_next_reset_censors_observation(self):
        result=example([1,2],[3,7])
        row=result["post_reset_action_recovery"][0]["actions"][0]
        self.assertEqual(row["status"],"censored_by_next_reset")
        self.assertEqual(row["observed_until_game_seconds"],Decimal(7))
        self.assertIsNone(row["recovery_duration_game_seconds"])

    def test_final_reset_censors_at_horizon(self):
        row=example([1],[3])["post_reset_action_recovery"][0]["actions"][0]
        self.assertEqual(row["status"],"right_censored_at_horizon")
        self.assertEqual(row["observed_until_game_seconds"],Decimal(12))
        zero=example([],[3])["post_reset_action_recovery"][0]["actions"][0]
        self.assertEqual(zero["status"],"preserved_or_already_recovered")
        self.assertEqual(zero["recovery_duration_game_seconds"],Decimal(0))

    def test_reset_event_tamper_detected(self):
        result=example([1],[3])
        records=result["reset_transition_audits"]
        with self.assertRaisesRegex(ValueError,"count differs"):
            summarize_action_recovery(records,[],Decimal(12))
        with self.assertRaisesRegex(ValueError,"sequence"):
            summarize_action_recovery(records,[{
                "time":Decimal(4),"type":"scheduled_reset","id":"r","count":1}],Decimal(12))

if __name__=="__main__":
    unittest.main()
