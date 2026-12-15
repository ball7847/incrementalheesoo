import unittest
from decimal import Decimal
from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle

class AutomationBatchTests(unittest.TestCase):
    def case(self, spending, batch=5, maximum=10):
        model=build_model({"currencies":{"ore":{"initial":"10"}},"actions":{"miner":{"cost":{"ore":"2"},"ratio":"2","max_level":maximum}}})
        structure=build_structure({"automations":{"auto":{"acquisition":"free_unlock","operation":"purchase_action","target":"miner","interval":"1","batch_limit":batch,"spending":spending}}},currencies=["ore"],actions=["miner"])
        a=run_automation_lifecycle(model,structure,"1","1",reset_schedule=[])
        b=run_automation_lifecycle(model,structure,"1","1",reset_schedule=[],accelerated=True)
        self.assertEqual(a["state"],b["state"])
        self.assertEqual(a["events"],b["events"])
        return a

    def test_sum(self):
        r=self.case("sum")
        self.assertEqual(r["state"]["action_levels"]["miner"],2)
        self.assertEqual(r["state"]["balances"]["ore"],Decimal(4))
        self.assertEqual(r["executed_actions"],{"auto":1})
        self.assertEqual(r["automatic_purchased_levels"],{"auto":2})

    def test_last(self):
        r=self.case("last")
        self.assertEqual(r["state"]["action_levels"]["miner"],3)
        self.assertEqual(r["state"]["balances"]["ore"],Decimal(2))

    def test_none(self):
        r=self.case("none")
        self.assertEqual(r["state"]["action_levels"]["miner"],3)
        self.assertEqual(r["state"]["balances"]["ore"],Decimal(10))

    def test_cap(self):
        r=self.case("none",maximum=2)
        self.assertEqual(r["automatic_purchased_levels"],{"auto":2})

    def test_invalid(self):
        for spending,batch in [("invalid",1),("sum",0),("sum",1001),("sum",True)]:
            with self.subTest(spending=spending,batch=batch),self.assertRaises(ValueError):
                self.case(spending,batch)
