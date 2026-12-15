import copy
from decimal import Decimal
import unittest

from balance.model import build_model
from balance.structural_lifecycle import build_structure, new_structure_state, apply_structure_event
from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.reset_transition_audit import audit_reset_state_transition


class ResetTransitionAuditTests(unittest.TestCase):
    def model(self):
        economy=build_model({
            "currencies":{"ore":{"rate":"2"},"core":{"rate":"0"}},
            "actions":{"miner":{"cost":{"ore":"2"},"max_level":1}}
        })
        structure=build_structure({"resets":{"prestige":{
            "requires":[{"type":"currency_at_least","id":"ore","value":"2"}],
            "reset_currencies":["ore"],"reset_actions":["miner"],
            "reward_currency":"core","reward_amount":"3",
            "preserve_if":{"ore":[{"type":"currency_at_least","id":"ore","value":"6"}]},
            "preserve_actions_if":{"miner":[{"type":"currency_at_least","id":"ore","value":"6"}]}
        }}},currencies=["ore","core"],actions=["miner"])
        return economy,structure

    def test_actual_reset_preserves_only_if_predicate_true(self):
        economy,structure=self.model()
        result=run_automation_lifecycle(economy,structure,"6","1",
            manual_action_schedule=[{"time":"1","id":"miner"}],
            reset_schedule=[{"time":"2","id":"prestige"},
                            {"time":"6","id":"prestige"}])
        self.assertEqual(len(result["reset_transition_audits"]),2)
        first,second=result["reset_transition_audits"]
        self.assertEqual(first["kind"],"scheduled_reset")
        ore_first=next(x for x in first["targets"] if x["id"]=="ore")
        ore_second=next(x for x in second["targets"] if x["id"]=="ore")
        self.assertFalse(ore_first["preserved"])
        self.assertTrue(ore_second["preserved"])
        self.assertEqual(first["reward_observed"],Decimal(3))
        self.assertEqual(second["count"],2)
        self.assertTrue(result["currency_conservation"]["all_balanced"])

    def test_automatic_reset_records_actual_transition(self):
        economy,structure=self.model()
        result=run_automation_lifecycle(economy,structure,"3","1",
            automatic_reset_policy=[{"id":"prestige","earliest_time":"1",
                                     "min_interval":"1","max_executions":1}])
        self.assertEqual(len(result["reset_transition_audits"]),1)
        self.assertEqual(result["reset_transition_audits"][0]["kind"],"automatic_reset")

    def test_tampered_reset_state_is_rejected(self):
        economy,structure=self.model()
        before=new_structure_state(balances={"ore":Decimal(4),"core":Decimal(0)},
                                   action_levels={"miner":0})
        after=apply_structure_event(structure,before,"resets","prestige")
        corrupted=copy.deepcopy(after)
        corrupted["balances"]["core"]=Decimal(99)
        with self.assertRaisesRegex(ValueError,"Static reset reward mismatch"):
            audit_reset_state_transition(structure,before,corrupted,"prestige",
                                         time=Decimal(2),kind="scheduled_reset")
        corrupted=copy.deepcopy(after)
        corrupted["action_levels"]["miner"]=1
        with self.assertRaisesRegex(ValueError,"Reset preservation contract mismatch"):
            audit_reset_state_transition(structure,before,corrupted,"prestige",
                                         time=Decimal(2),kind="scheduled_reset")
        corrupted=copy.deepcopy(after)
        corrupted["layers"].add("invented")
        with self.assertRaisesRegex(ValueError,"undeclared state"):
            audit_reset_state_transition(structure,before,corrupted,"prestige",
                                         time=Decimal(2),kind="scheduled_reset")

    def test_zero_target_reset_is_audited_without_invented_purchases(self):
        economy=build_model({"currencies":{"ore":{"rate":"2"},"core":{"rate":"0"}}})
        structure=build_structure({"resets":{"r":{
            "requires":[{"type":"currency_at_least","id":"ore","value":"2"}],
            "reward_currency":"core","reward_amount":"1",
            "reset_currencies":[]}}},currencies=["ore","core"],actions=[])
        result=run_automation_lifecycle(economy,structure,"2","1",
            reset_schedule=[{"time":"1","id":"r"}])
        row=result["reset_transition_audits"][0]
        self.assertEqual(row["targets"],[])
        self.assertEqual(row["reward_observed"],Decimal(1))
        self.assertEqual(result["state"]["balances"]["ore"],Decimal(4))

if __name__=="__main__":
    unittest.main()
