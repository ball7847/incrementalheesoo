"""Audited source-runtime Shark automation interval catalog, not an autoplay bot.

Values are captured from original fixed-commit VM initial state, and neither
purchase prerequisites nor gameplay unlock/activation times are present.
"""
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path

from .model import amount

ROOT = Path(__file__).resolve().parents[1]
SHARK_SHA = "7c4003568bc62e070cb35e612674efce9ee2ef90"


def shark_original_automation_intervals(*, root=ROOT):
    base = Path(root)
    path = base / "games/shark/automation-interval-samples.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    evidence = json.loads((base / "sources/deployment-evidence.json").read_text(encoding="utf-8"))
    source_entries = [x for x in evidence if x.get("game_id") == "shark"]
    if len(source_entries) != 56 or any(
        x.get("comparison_commit") != SHARK_SHA for x in source_entries
    ):
        raise ValueError("Pinned Shark source inventory has changed")
    if data.get("game_id") != "shark" or data.get("source_commit") != SHARK_SHA:
        raise ValueError("Shark original runtime commit mismatch")
    if data.get("scope") != "source_runtime_automation_interval_initial_state":
        raise ValueError("Unexpected Shark automation observation scope")
    rows = data["rows"]
    if len(rows) != 23 or data.get("fps") != 30:
        raise ValueError("Shark automation registry or source FPS changed")
    minimum = data["min_interval"]
    if not isinstance(minimum, (float, int)) or abs(minimum - 1 / 30) > 1e-12:
        raise ValueError("Shark minimum interval differs from source FPS")
    ids = set()
    report_rows = []
    counts = Counter()
    for row in rows:
        ident = row["id"]
        if not isinstance(ident, str) or not ident or ident in ids:
            raise ValueError("Invalid or duplicate automation ID")
        ids.add(ident)
        max_level = row["max_level"]
        if (isinstance(max_level, bool) or not isinstance(max_level, int)
                or max_level != row["expected_max"] or max_level < 1):
            raise ValueError("Original automation max-level mismatch")
        base_interval, reduction = row["base_interval"], row["reduction"]
        if (not 0 < reduction < 1 or base_interval <= 0
                or abs(row["cap_interval"] - minimum) > 1e-12
                or abs(row["first_level_interval"] -
                       max(base_interval * reduction, minimum)) > 1e-12):
            raise ValueError("Shark automation source sample interval mismatch")
        cost = amount(row["first_cost"])
        if not cost:
            raise ValueError("Automation first cost must be positive")
        currency = row["currency"]
        if not isinstance(currency, str) or not currency:
            raise ValueError("Missing automation source currency")
        counts[currency] += 1
        report_rows.append({
            "source_id": "shark/automation/" + ident,
            "automation_id": ident,
            "source_cost_currency": currency,
            "source_first_cost": str(cost),
            "source_base_interval_seconds": base_interval,
            "source_reduction_factor": reduction,
            "source_max_level": max_level,
            "observed_first_level_interval_seconds": row["first_level_interval"],
            "observed_minimum_interval_seconds": row["cap_interval"],
            "source_default_unlocked": row["default_unlock"],
            "first_unlock_seconds": None,
            "first_purchase_seconds": None,
            "first_activation_seconds": None,
            "first_automatic_execution_seconds": None,
            "source_late_game_player_state_verified": False,
            "generic_engine_runtime_parity_verified": False,
        })
    return {
        "game_id": "shark",
        "source_commit": SHARK_SHA,
        "status": "original_vm_initial_state_automation_interval_contract",
        "automation_count": len(report_rows),
        "fps": data["fps"],
        "min_interval_seconds_source_number": minimum,
        "first_cost_currency_counts": dict(sorted(counts.items())),
        "source_provenance_file": "sources/deployment-evidence.json",
        "original_observation_file": "games/shark/automation-interval-samples.json",
        "automations": report_rows,
        "actual_first_unlock_times_verified": 0,
        "whole_game_automation_runtime_verified": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Source VM initial-state interval and cost records, NOT any 23 "
            "fully executed unlock/purchase/activation schedules. Late-game "
            "effects, automation processing order, offline, original FPS "
            "clock and reset retention require further source experiments."
        ),
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    payload = json.dumps(shark_original_automation_intervals(root=args.root),
                         ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
