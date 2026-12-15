import unittest
from decimal import Decimal
from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle


class CurrencyLedgerTests(unittest.TestCase):
    def test_manual_spend_and_production_are_accounted(self):
        econ=build_model({"currencies":{"ore":{"initial":"0","rate":"2"}},
            "actions":{"miner":{"cost":{"ore":"4"},"max_level":1,
                                "production":{"ore":"1"}}}})
        struct=build_structure({},currencies=["ore"],actions=["miner"])
        run=run_automation_lifecycle(econ,struct,"4","1",
            manual_action_schedule=[{"id":"miner","time":"2"}])
        ledger=run["currency_ledger"]["ore"]
        self.assertEqual(ledger["spent_manual"],Decimal(4))
        self.assertEqual(ledger["produced"],Decimal(10))
        self.assertEqual(run["state"]["balances"]["ore"],Decimal(6))
        self.assertEqual(ledger["spent_automatic"],Decimal(0))
        self.assertEqual(ledger["reset_wiped"],Decimal(0))

    def test_reset_wipe_reward_separate_from_spending(self):
        econ=build_model({"currencies":{"ore":{"rate":"2"},
                                       "core":{"rate":"0"}}})
        struct=build_structure({"resets":{"prestige":{
            "requires":[{"type":"currency_at_least","id":"ore","value":"2"}],
            "reward_currency":"core","reward_amount":"3",
            "reset_currencies":["ore"]}}},currencies=["ore","core"],actions=[])
        run=run_automation_lifecycle(econ,struct,"3","1",
            reset_schedule=[{"time":"2","id":"prestige"}])
        self.assertEqual(run["currency_ledger"]["ore"]["reset_wiped"],Decimal(4))
        self.assertEqual(run["currency_ledger"]["core"]["reset_reward"],Decimal(3))
        self.assertEqual(run["currency_ledger"]["ore"]["spent_manual"],Decimal(0))

    def test_accelerated_gross_flow_equals_fixed_without_hardcap(self):
        econ=build_model({"currencies":{"ore":{"rate":"2"}}})
        struct=build_structure({},currencies=["ore"],actions=[])
        fixed=run_automation_lifecycle(econ,struct,"100","1",accelerated=False)
        fast=run_automation_lifecycle(econ,struct,"100","1",accelerated=True)
        self.assertEqual(fixed["currency_ledger"],fast["currency_ledger"])
        self.assertEqual(fast["currency_ledger"]["ore"]["produced"],Decimal(200))

    def test_hardcap_only_records_retained_production(self):
        econ=build_model({"currencies":{"ore":{"rate":"3","cap":"5"}}})
        struct=build_structure({},currencies=["ore"],actions=[])
        run=run_automation_lifecycle(econ,struct,"5","1")
        self.assertEqual(run["currency_ledger"]["ore"]["produced"],Decimal(5))
        self.assertEqual(run["state"]["balances"]["ore"],Decimal(5))

if __name__=="__main__":
    unittest.main()
