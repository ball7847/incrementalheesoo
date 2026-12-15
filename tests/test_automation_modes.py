import unittest
from decimal import Decimal
from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle

class AutomationModesTests(unittest.TestCase):
    def run_case(self, **changes):
        raw = {"requires":[{"type":"currency_at_least","id":"ore","value":"3"}],
               "operation":"purchase_action","target":"miner","interval":"4",
               "acquisition":"free_unlock","clock":"tick_phase","phase_ticks":1}
        raw.update(changes)
        economy=build_model({"currencies":{"ore":{"rate":"1"}},"actions":{"miner":{"cost":{"ore":"1"},"max_level":3}}})
        structure=build_structure({"automations":{"auto":raw}},currencies=["ore"],actions=["miner"])
        kw=dict(auto_purchase=False,reset_schedule=[])
        slow=run_automation_lifecycle(economy,structure,"20","1",**kw)
        fast=run_automation_lifecycle(economy,structure,"20","1",accelerated=True,**kw)
        self.assertEqual(slow["events"],fast["events"])
        self.assertEqual(slow["state"],fast["state"])
        return fast

    def test_free_phase(self):
        r=self.run_case()
        self.assertEqual([e["time"] for e in r["events"] if e["type"]=="automation_granted"],[Decimal(3)])
        self.assertEqual([e["time"] for e in r["events"] if e["type"]=="automatic_action"],[Decimal(5),Decimal(9),Decimal(13)])

    def test_same_tick_phase(self):
        r=self.run_case(phase_ticks=3)
        self.assertEqual([e["time"] for e in r["events"] if e["type"]=="automatic_action"][0],Decimal(3))

    def test_activation_relative(self):
        r=self.run_case(clock="activation_interval",phase_ticks=0)
        self.assertEqual([e["time"] for e in r["events"] if e["type"]=="automatic_action"][0],Decimal(7))

    def test_invalid(self):
        for changes in ({"phase_ticks":4},{"phase_ticks":-1},{"acquisition":"free_unlock","cost":{"ore":1}},{"clock":"unknown"}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                self.run_case(**changes)
