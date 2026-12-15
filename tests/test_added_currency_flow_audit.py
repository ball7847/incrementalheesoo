import copy
import json
from pathlib import Path
import unittest

from balance.added_currency_flow_audit import audit_added_currency_flows

FIXTURE = Path(__file__).resolve().parents[1]/"balance/examples/added-currency-flow-audit.json"


def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class AddedCurrencyFlowTests(unittest.TestCase):
    def test_production_and_spending_in_same_policy(self):
        spec = fixture()
        unchanged = copy.deepcopy(spec)
        result = audit_added_currency_flows(spec)
        self.assertEqual(spec, unchanged)
        rows = {r["candidate_id"]: r for r in result["candidate_results"]}
        self.assertTrue(rows["circulating"]["currency_flow_qualified"])
        p = rows["circulating"]["added_currencies"][0]["policies"][0]
        self.assertEqual(p["status"], "produced_and_spent")
        self.assertEqual(str(p["purchase_spend"]), "2")
        self.assertEqual(result["currency_flow_qualified_ids"], ["circulating"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_produced_without_spending_is_ineligible(self):
        rows = audit_added_currency_flows(fixture())["candidate_results"]
        p = rows[1]["added_currencies"][0]["policies"][0]
        self.assertEqual(p["status"], "produced_not_spent")
        self.assertFalse(rows[1]["currency_flow_qualified"])

    def test_preloaded_stock_without_inflow_is_not_qualifying(self):
        spec = fixture()
        spec["portfolio"]["candidates"][0]["changes"][0]["definition"] = {
            "initial": "5", "rate": "0"}
        result = audit_added_currency_flows(spec)
        row = result["candidate_results"][0]
        self.assertEqual(row["added_currencies"][0]["policies"][0]["status"],
                         "spent_without_new_inflow")
        self.assertFalse(row["currency_flow_qualified"])

    def test_wrong_contract_rejected(self):
        for spec in ({}, [], {"portfolio": {}, "certified": True}):
            with self.assertRaises(ValueError):
                audit_added_currency_flows(spec)

if __name__ == "__main__":
    unittest.main()
