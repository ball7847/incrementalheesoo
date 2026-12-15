import copy
import json
from pathlib import Path
import unittest
from importlib.util import module_from_spec, spec_from_file_location

ROOT=Path(__file__).resolve().parents[1]
INDEX=ROOT/"growth-models/source-automation-clock-contracts.json"
SCRIPT=ROOT/"growth-models/source_automation_clock_contracts.py"
spec=spec_from_file_location("source_automation_clock_contracts_test",SCRIPT)
module=module_from_spec(spec)
spec.loader.exec_module(module)


def fixture():
    return json.loads(INDEX.read_text(encoding="utf-8"))


class SourceAutomationClockContractTests(unittest.TestCase):
    def test_three_pinned_games_and_clock_units_are_not_converted(self):
        original=fixture()
        before=copy.deepcopy(original)
        result=module.validate_automation_contracts(original)
        self.assertEqual(original,before)
        self.assertEqual(result["source_game_count"],3)
        self.assertEqual(result["observed_declaration_count"],33)
        self.assertFalse(result["source_clock_conversion_performed"])
        self.assertFalse(result["real_time_unlock_schedule_verified"])
        ce=next(r for r in result["automation_rules"] if r["game"]=="ce")
        self.assertEqual(ce["trigger_clock"],"source_tick_index")
        self.assertIsNone(ce["source_interval_seconds"])
        self.assertIsNone(ce["first_execution_time"])

    def test_dd_source_deployment_conflict_preserved(self):
        result=module.validate_automation_contracts(fixture())
        dd=[r for r in result["automation_rules"] if r["game"]=="dd"]
        self.assertEqual(len(dd),3)
        self.assertTrue(all(not r["deployed_runtime_parity_verified"] for r in dd))
        self.assertFalse(result["source_deployment_parity_verified"])

    def test_tampered_source_pin_or_broad_certification_rejected(self):
        value=fixture()
        value["source_files"]["shark"]["blob_sha"]="0"*40
        with self.assertRaisesRegex(ValueError,"SHA differs"):
            module.validate_automation_contracts(value)
        value=fixture()
        value["full_game_automation_parity_verified"]=True
        with self.assertRaises(ValueError):
            module.validate_automation_contracts(value)

    def test_local_adapter_rejects_source_override(self):
        from balance.source_automation_clock_catalog import evaluate_source_automation_contracts
        result=evaluate_source_automation_contracts({})
        self.assertEqual(result["observed_declaration_count"],33)
        for bad in ([],None,{"source":"other"}):
            with self.assertRaises(ValueError):
                evaluate_source_automation_contracts(bad)

if __name__=="__main__":
    unittest.main()
