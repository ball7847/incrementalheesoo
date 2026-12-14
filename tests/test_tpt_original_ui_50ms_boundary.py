"""Original browser evidence for cached P baseAmount lag at the 50ms UI threshold."""
from decimal import Decimal
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "games/tpt/tpt-original-ui-50ms-boundary-summary.json"
UI = ROOT / "games/tpt/tpt-native-ui-two-prestige-summary.json"


class PinnedOriginalVueBoundaryEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.actual = json.loads(EVIDENCE.read_text(encoding="utf-8"), parse_float=Decimal)
        cls.ui = json.loads(UI.read_text(encoding="utf-8"), parse_float=Decimal)

    def test_official_pin_and_source_ui_event_times(self):
        self.assertEqual(self.actual["source_commit"], self.ui["source_commit"])
        self.assertTrue(self.actual["original_game_executed"])
        self.assertTrue(self.actual["original_Vue_UI_clicked"])
        self.assertFalse(self.actual["automatic_balance_ready"])
        original = {row["policy"]: row for row in self.ui["policies"]}
        self.assertEqual(set(row["policy"] for row in self.actual["policies"]),
                         {"buy-now", "buy-at2"})
        for row in self.actual["policies"]:
            with self.subTest(row=row["policy"]):
                self.assertEqual(row["readyAt"], original[row["policy"]]["readyAt"])
                self.assertEqual(row["clickedAt"], original[row["policy"]]["secondClickedAt"])

    def test_cached_base_amount_is_one_tick_behind_current_points(self):
        for row in self.actual["policies"]:
            with self.subTest(row=row["policy"]):
                before, after = row["preceding"], row["reached"]
                self.assertEqual(after["time"] - before["time"], Decimal("0.05"))
                self.assertEqual(Decimal(before["points"]), Decimal("10.000000000000007"))
                self.assertEqual(Decimal(before["cachedBaseAmount"]), Decimal("9.950000000000006"))
                self.assertEqual(Decimal(after["cachedBaseAmount"]), Decimal(before["points"]))
                self.assertEqual(Decimal(after["points"]), Decimal("10.050000000000008"))
                self.assertEqual(Decimal(before["cachedRequires"]), Decimal(10))
                self.assertEqual(Decimal(after["cachedRequires"]), Decimal(10))
                self.assertEqual(before["layerType"], "normal")
                self.assertTrue(before["cachedBaseAmountBelowRequires"])
                self.assertFalse(after["cachedBaseAmountBelowRequires"])
                self.assertFalse(before["canReset"])
                self.assertTrue(after["canReset"])
                self.assertTrue(before["resetLocked"])
                self.assertFalse(after["resetLocked"])

    def test_no_fabricated_cross_game_certification(self):
        self.assertFalse(self.actual["full_game_verified"])
        self.assertFalse(self.actual["human_time_verified"])
        self.assertIn("no new E4/M3", self.actual["model_level"])


if __name__ == "__main__":
    unittest.main()
