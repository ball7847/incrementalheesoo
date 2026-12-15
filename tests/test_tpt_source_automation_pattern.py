import json
from pathlib import Path
import unittest
from balance.source_automation_archetypes import load_automation_archetypes

ROOT=Path(__file__).resolve().parents[1]

class TptSourceAutomationPatternTests(unittest.TestCase):
    def test_verified_tpt_automation_not_absent(self):
        result=load_automation_archetypes()
        tpt=next(row for row in result["patterns"] if row["game_id"]=="tpt")
        self.assertEqual(tpt["clock"],"once_per_source_calc_dispatch")
        self.assertIn("autoPrestige",tpt["trigger"])
        self.assertIn("milestone",tpt["acquisition"])
        self.assertIn("tick",tpt["blocking_gaps"][0])
        self.assertFalse(tpt["original_parity_supported"])
        self.assertFalse(tpt["source_game_automation_ready"])

    def test_second_tpt_source_is_pinned_and_verified(self):
        evidence=json.loads((ROOT/"sources/deployment-evidence.json").read_text(encoding="utf-8"))
        matches=[x for x in evidence if x["game_id"]=="tpt" and x["repository_path"]=="js/layers.js"]
        self.assertEqual(len(matches),1)
        self.assertEqual(matches[0]["sha256"],"4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04")
        self.assertEqual(matches[0]["status"],"VERIFIED")
