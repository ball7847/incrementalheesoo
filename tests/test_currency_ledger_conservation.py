import copy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.currency_ledger_conservation import reconcile_currency_ledger
from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.structural_design_portfolio import evaluate_design_portfolio


class CurrencyLedgerConservationTests(unittest.TestCase):
    def test_manual_production_spending_and_initial_balance(self):
        econ=build_model({"currencies":{"ore":{"initial":"3","rate":"2"}},
            "actions":{"miner":{"cost":{"ore":"4"},"max_level":1,"production":{"ore":"1"}}}})
        structure=build_structure({},currencies=["ore"],actions=["miner"])
        for accelerated in (False,True):
            with self.subTest(accelerated=accelerated):
                res=run_automation_lifecycle(econ,structure,"4","1",accelerated=accelerated,
                    manual_action_schedule=[{"time":"2","id":"miner"}])
                row=res["currency_conservation"]["currencies"]["ore"]
                self.assertTrue(row["balanced"])
                self.assertEqual(row["difference"],Decimal(0))
                self.assertEqual(row["initial"]+row["produced"]-row["purchase_spend"],
                                 row["final"])

    def test_reset_reward_wipe_and_preserve_are_conserved(self):
        econ=build_model({"currencies":{"ore":{"rate":"2"},"core":{"rate":"0"}}})
        structure=build_structure({"resets":{"prestige":{
            "requires":[{"type":"currency_at_least","id":"ore","value":"2"}],
            "reward_currency":"core","reward_amount":"3",
            "reset_currencies":["ore"]}}},currencies=["ore","core"],actions=[])
        res=run_automation_lifecycle(econ,structure,"3","1",reset_schedule=[
            {"time":"2","id":"prestige"}])
        report=res["currency_conservation"]["currencies"]
        self.assertTrue(res["currency_conservation"]["all_balanced"])
        self.assertEqual(report["ore"]["reset_wiped"],Decimal(4))
        self.assertEqual(report["core"]["reset_reward"],Decimal(3))
        self.assertEqual(report["ore"]["final"],Decimal(2))

    def test_detects_corrupt_or_negative_ledger(self):
        zeros={key:Decimal(0) for key in (
            "produced","reset_reward","spent_manual","spent_automatic",
            "spent_layer","spent_automation","spent_speed","reset_wiped")}
        with self.assertRaisesRegex(ValueError,"mismatch"):
            reconcile_currency_ledger({"ore":Decimal(0)},{"ore":Decimal(1)},{"ore":zeros})
        broken=copy.deepcopy(zeros)
        broken["produced"]=Decimal("-1")
        with self.assertRaisesRegex(ValueError,"nonnegative"):
            reconcile_currency_ledger({"ore":Decimal(0)},{"ore":Decimal(0)},{"ore":broken})
        with self.assertRaisesRegex(ValueError,"match initial"):
            reconcile_currency_ledger({"ore":Decimal(0)},{"ore":Decimal(0)},{})
        with self.assertRaisesRegex(ValueError,"missing or unknown"):
            reconcile_currency_ledger({"ore":Decimal(0)},{"ore":Decimal(0)},{"ore":{"produced":Decimal(0)}})

    def test_portfolio_exposes_per_currency_balances_and_accounting(self):
        path=Path(__file__).resolve().parents[1]/"balance/examples/added-currency-flow-audit.json"
        raw=json.loads(path.read_text(encoding="utf-8"))
        report=evaluate_design_portfolio(raw["portfolio"])
        circulating=next(x for x in report["candidate_results"] if x["id"]=="circulating")
        row=circulating["policies"]["manual"]
        self.assertTrue(row["currency_conservation"]["all_balanced"])
        self.assertIn("crystal",row["terminal_balances"])
        self.assertEqual(row["terminal_balances"]["crystal"],
                         row["currency_conservation"]["currencies"]["crystal"]["final"])
        self.assertIsNone(report["baseline"]["policies"]["manual"]["currency_conservation"])

if __name__=="__main__":
    unittest.main()
