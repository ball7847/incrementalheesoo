import copy
import json
from pathlib import Path
import tempfile
import unittest

from balance.source_automation_archetypes import load_automation_archetypes, main


class SourceAutomationArchetypesTests(unittest.TestCase):
    def test_each_target_is_present_with_source_and_no_parity_promotion(self):
        report=load_automation_archetypes()
        self.assertEqual(len(report["patterns"]),6)
        self.assertFalse(report["automatic_balance_ready"])
        self.assertTrue(all(not x["original_parity_supported"] for x in report["patterns"]))
        self.assertEqual(report["games_present"],["ad","ce","dd","imr","shark","tpt"])
        by={x["game_id"]:x for x in report["patterns"]}
        self.assertEqual(by["ce"]["clock"],"tick_index_phase")
        self.assertEqual(by["ad"]["clock"],"recorded_real_time_played_ms")
        self.assertEqual(by["tpt"]["clock"],"once_per_source_calc_dispatch")

    def test_tampered_pointer_is_rejected_without_change_to_project(self):
        source=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            fake=Path(directory)
            (fake/"comparisons").mkdir()
            (fake/"sources").mkdir()
            (fake/"games/ad").mkdir(parents=True)
            for item in ("comparisons/automation-archetypes.json",
                         "sources/deployment-evidence.json","sources/games.json",
                         "games/ad/inventory.json"):
                content=(source/item).read_text(encoding="utf-8")
                (fake/item).write_text(content,encoding="utf-8")
            path=fake/"comparisons/automation-archetypes.json"
            rows=json.loads(path.read_text(encoding="utf-8"))
            rows["patterns"][0]["sha256"]="f"*64
            path.write_text(json.dumps(rows),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"mismatch"):
                load_automation_archetypes(fake)

    def test_cli_report(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/"patterns.json"
            main(["--output",str(output)])
            report=json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(len(report["patterns"]),6)
        self.assertFalse(report["original_game_parity_verified"])

if __name__=="__main__":
    unittest.main()
