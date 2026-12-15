import copy
import json
from pathlib import Path
import unittest
from balance.structural_web_app import evaluate_request,EXAMPLES,encode,ROOT

class StructuralWebAppTests(unittest.TestCase):
    def test_all_modes_execute_without_approval(self):
        for mode,name in EXAMPLES.items():
            with self.subTest(mode=mode):
                spec=json.loads((ROOT/"balance/examples"/name).read_text(encoding="utf-8"))
                before=copy.deepcopy(spec)
                result=evaluate_request({"mode":mode,"specification":spec})
                self.assertEqual(before,spec)
                self.assertFalse(result["automatic_balance_ready"])
                self.assertFalse(result["original_game_parity_verified"])
                self.assertFalse(result["user_game_changes_applied"])
                self.assertIsInstance(json.dumps(result,default=encode),str)

    def test_unknown_modes_and_extra_fields_rejected(self):
        for value in ({},{"mode":"bad","specification":{}},
                      {"mode":"grid","specification":{},"inject":1}):
            with self.assertRaises(ValueError):
                evaluate_request(value)

    def test_static_assets_are_locally_served(self):
        for f in ("index.html","style.css","app.js"):
            self.assertTrue((ROOT/"web/structural-workbench"/f).is_file())
