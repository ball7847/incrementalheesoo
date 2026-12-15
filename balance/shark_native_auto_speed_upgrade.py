"""Two source-confirmed early Shark auto *speed upgrade* purchases.

The original buyAutomation improves interval level; it does not purchase or
activate the automation itself. Only the shark/su cost models are mapped.
"""
from decimal import Decimal
import json
from pathlib import Path
import argparse

from .model import amount
from .shark_automation_intervals import shark_original_automation_intervals


SOURCE_RATIOS = {"shark": Decimal(3), "su": Decimal(2)}


def upgrade_shark_automation_speed(*, automation_id, balance, level, unlocked):
    if automation_id not in SOURCE_RATIOS:
        raise ValueError("Only shark/su SHA-pinned cost curves are mapped")
    if not isinstance(unlocked, bool):
        raise ValueError("Unlock must be an externally verified boolean")
    if isinstance(level, bool) or not isinstance(level, int):
        raise ValueError("Level must be a nonnegative integer")
    funds = amount(balance)
    registry = shark_original_automation_intervals()
    source = next(x for x in registry["automations"]
                  if x["automation_id"] == automation_id)
    maximum = source["source_max_level"]
    if not 0 <= level <= maximum:
        raise ValueError("Speed level is outside original source bounds")
    ratio = SOURCE_RATIOS[automation_id]
    first_cost = Decimal(source["source_first_cost"])

    def cost_at(level_before_buy):
        return first_cost * ratio ** level_before_buy

    status, new_level, debit = "unchanged", level, Decimal(0)
    if not unlocked:
        status = "locked"
    elif level >= maximum:
        status = "already_maxed"
    elif funds < cost_at(level):
        status = "insufficient_currency"
    else:
        # The original source bulk() computes the highest affordable next
        # tier and debits only that *last* tier, NOT the arithmetic sum.
        # An exact bounded integer search avoids log-rounding at boundaries.
        low, high = level + 1, maximum
        best = low
        while low <= high:
            mid = (low + high) // 2
            if cost_at(mid - 1) <= funds:
                best = mid
                low = mid + 1
            else:
                high = mid - 1
        new_level, debit, status = best, cost_at(best - 1), "speed_level_purchased"
    return {
        "game_id": "shark",
        "status": status,
        "source_commit": registry["source_commit"],
        "automation_id": automation_id,
        "currency": source["source_cost_currency"],
        "speed_level_before": level,
        "speed_level_after": new_level,
        "spent_on_last_tier_only": debit,
        "balance_after": funds - debit,
        "next_speed_upgrade_cost": (
            cost_at(new_level) if new_level < maximum else None),
        "source_unlock_predicate_computed": False,
        "source_activation_toggle_invoked": False,
        "source_trigger_executed": False,
        "observed_original_purchase_time_seconds": None,
        "source_entire_game_parity_verified": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Two original SHA-pinned source cost curves only, using exact "
            "Decimal integer comparison rather than original JS log-based "
            "bulk inversion. Original VM boundary regression is separate. "
            "This purchase changes speed level; it is not an automatic "
            "action trigger, activation or full automation unlock."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    outcome = upgrade_shark_automation_speed(**spec)
    payload = json.dumps(outcome,
                         default=lambda x: str(x) if isinstance(x, Decimal) else None,
                         ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
