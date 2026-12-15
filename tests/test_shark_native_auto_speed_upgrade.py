import unittest
from decimal import Decimal

from balance.shark_native_auto_speed_upgrade import upgrade_shark_automation_speed


class SharkSourceSpeedUpgradeTests(unittest.TestCase):
    def buy(self, ident="shark", balance="10000", level=0, unlocked=True):
        return upgrade_shark_automation_speed(
            automation_id=ident, balance=balance, level=level,
            unlocked=unlocked)

    def test_source_shark_bulk_uses_last_tier_not_total(self):
        result = self.buy()
        self.assertEqual(result["speed_level_after"], 3)
        self.assertEqual(result["spent_on_last_tier_only"], Decimal(9000))
        self.assertEqual(result["balance_after"], Decimal(1000))
        self.assertEqual(result["currency"], "prestige")
        self.assertFalse(result["source_activation_toggle_invoked"])
        self.assertFalse(result["source_trigger_executed"])
        self.assertIsNone(result["observed_original_purchase_time_seconds"])

    def test_source_su_bulk_and_interval_upgrades(self):
        result = self.buy("su")
        self.assertEqual(result["speed_level_after"], 4)
        self.assertEqual(result["spent_on_last_tier_only"], Decimal(8000))
        self.assertEqual(result["balance_after"], Decimal(2000))
        self.assertEqual(result["next_speed_upgrade_cost"], Decimal(16000))

    def test_exact_first_cost_and_unaffordable(self):
        eligible = self.buy(balance="1000")
        self.assertEqual(eligible["speed_level_after"], 1)
        self.assertEqual(eligible["balance_after"], 0)
        insufficient = self.buy(balance="999")
        self.assertEqual(insufficient["speed_level_after"], 0)
        self.assertEqual(insufficient["spent_on_last_tier_only"], 0)
        self.assertEqual(insufficient["status"], "insufficient_currency")

    def test_unlocked_is_separate_from_purchase_and_activation(self):
        result = self.buy(unlocked=False)
        self.assertEqual(result["status"], "locked")
        self.assertEqual(result["balance_after"], Decimal("10000"))
        self.assertEqual(result["speed_level_after"], 0)
        self.assertFalse(result["source_unlock_predicate_computed"])

    def test_progression_thresholds(self):
        for ratio, ident in ((3, "shark"), (2, "su")):
            for requested_level in range(1, 8):
                budget = Decimal(1000) * ratio ** (requested_level - 1)
                with self.subTest(ident=ident, requested_level=requested_level):
                    actual = self.buy(ident, balance=str(budget))
                    self.assertEqual(actual["speed_level_after"], requested_level)
                    self.assertEqual(actual["spent_on_last_tier_only"], budget)
                    self.assertEqual(actual["balance_after"], 0)

    def test_maxed_and_unsupported_cost_curves(self):
        result = self.buy(level=33)
        self.assertEqual(result["status"], "already_maxed")
        self.assertIsNone(result["next_speed_upgrade_cost"])
        for kwargs in (
            {"automation_id": "spu", "balance": "10000", "level": 0, "unlocked": True},
            {"automation_id": "shark", "balance": 1000, "level": -1, "unlocked": True},
            {"automation_id": "shark", "balance": 1000, "level": 0, "unlocked": "true"},
            {"automation_id": "shark", "balance": 1000.5, "level": 0, "unlocked": True},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                upgrade_shark_automation_speed(**kwargs)


if __name__ == "__main__":
    unittest.main()
