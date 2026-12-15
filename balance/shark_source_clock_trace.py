"""Isolated Shark automatic-trigger clock model using SHA-pinned source factors.

Intentionally separate from the hypothetical purchase_action automation
runtime. Python binary floats approximate original JavaScript Number semantics;
the original VM probe, not this adapter, establishes source behavior.
"""
from decimal import Decimal
import json
import argparse
import math
from pathlib import Path

from .shark_automation_intervals import shark_original_automation_intervals


def replay_shark_automation_clock(spec):
    if not isinstance(spec, dict) or set(spec) != {
        "automation_id", "initial_level", "initial_enabled",
        "initial_unlocked", "steps"
    }:
        raise ValueError("Require exact clock trace inputs")
    registry = shark_original_automation_intervals()
    records = {entry["automation_id"]: entry for entry in registry["automations"]}
    ident = spec["automation_id"]
    if not isinstance(ident, str) or ident not in records:
        raise ValueError("Unknown original Shark automation ID")
    source = records[ident]
    level = spec["initial_level"]
    if (isinstance(level, bool) or not isinstance(level, int)
            or not 0 <= level <= source["source_max_level"]):
        raise ValueError("Automation speed level out of source range")
    enabled, unlocked = spec["initial_enabled"], spec["initial_unlocked"]
    if not isinstance(enabled, bool) or not isinstance(unlocked, bool):
        raise ValueError("Enabled/unlocked must be explicit booleans")
    steps = spec["steps"]
    if not isinstance(steps, list) or not 1 <= len(steps) <= 10000:
        raise ValueError("Provide 1..10000 original clock calls")

    base = float(source["source_base_interval_seconds"])
    reduction = float(source["source_reduction_factor"])
    minimum = float(registry["min_interval_seconds_source_number"])
    timer = 0.0
    elapsed = 0.0
    triggers = 0
    history = []
    for number, row in enumerate(steps):
        if not isinstance(row, dict) or set(row) - {
            "dt", "level", "enabled", "unlocked", "omni_god"
        } or "dt" not in row:
            raise ValueError("Each step needs dt and known optional clock fields")
        val = row["dt"]
        if isinstance(val, bool) or not isinstance(val, (str, int, float, Decimal)):
            raise ValueError("dt must be a finite source-clock quantity")
        try:
            dt = float(val)
        except (ValueError, OverflowError):
            raise ValueError("Invalid dt") from None
        if not math.isfinite(dt) or dt < 0:
            raise ValueError("dt must be finite and nonnegative")
        if "level" in row:
            v = row["level"]
            if (isinstance(v, bool) or not isinstance(v, int)
                    or not 0 <= v <= source["source_max_level"]):
                raise ValueError("Level outside source range")
            level = v
        if "enabled" in row:
            if not isinstance(row["enabled"], bool):
                raise ValueError("Enabled must be a boolean")
            enabled = row["enabled"]
        if "unlocked" in row:
            if not isinstance(row["unlocked"], bool):
                raise ValueError("Unlock predicate must be explicitly observed")
            unlocked = row["unlocked"]
        god = row.get("omni_god", False)
        if not isinstance(god, bool):
            raise ValueError("Omni god must be a boolean")
        interval = max(minimum, base * (reduction ** level))
        count = 0
        if not god:
            if enabled and unlocked:
                timer += dt
                if timer >= interval:
                    timer %= interval
                    count = 1  # original calc.js if, not while
            else:
                timer = 0.0
        triggers += count
        elapsed += dt
        history.append({
            "call_index": number,
            "dt_seconds_as_source_number": dt,
            "cumulative_dt_seconds": elapsed,
            "interval_seconds": interval,
            "clock_remainder_seconds": timer,
            "trigger_calls_this_calc": count,
            "trigger_calls_cumulative": triggers,
            "speed_level": level,
            "enabled": enabled,
            "unlocked_observed_input": unlocked,
            "omni_god": god,
        })

    return {
        "status": "isolated_source_formula_clock_trace",
        "game_id": "shark",
        "source_commit": registry["source_commit"],
        "source_clock_file": "js/calc.js",
        "source_registry_file": "js/features/automation.js",
        "automation_id": ident,
        "speed_level_max": source["source_max_level"],
        "source_min_interval_seconds": minimum,
        "source_clock_call_count": len(steps),
        "trigger_call_count": triggers,
        "clock_state_after_last_call": timer,
        "trace": history,
        "full_original_calc_executed": False,
        "original_VM_source_fragment_executed_by_this_function": False,
        "unlock_predicates_computed_by_this_function": False,
        "real_player_automation_activation_time": None,
        "source_full_game_parity_certified": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Replays only the original clock scheduler formulas against "
            "explicit caller-supplied enabled/unlocked/speed-level states "
            "using binary64 floating point. It does not compute original "
            "unlock conditions, actual trigger economic effects, or real "
            "human/offline game time. Whole-source VM validation belongs "
            "to the separate SHA-pinned JavaScript probe."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    result = json.dumps(replay_shark_automation_clock(spec),
                        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
