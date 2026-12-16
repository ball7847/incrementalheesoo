"""Representative prefix fixed-tick vs conservative event-jump parity audit.

No full-horizon parity inference from a sampled prefix. Both executions use
the same synthetic scenario, event clocks and exact declared policy.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from .model import amount, integer
from .structural_scenario_cli import evaluate_structural_scenario, _json_safe

COMPARE_FIELDS = (
    "event_timeline", "final_state", "checkpoint_snapshots", "first_event_times_by_type",
    "reset_counts", "scheduled_reset_count", "automatic_reset_counts",
    "automation_trigger_attempts", "automatic_actions_executed",
    "manual_action_attempts", "manual_action_purchases",
    "currency_ledger", "currency_conservation", "reset_transition_audits",
    "automation_lifecycle_stages", "post_reset_action_recovery",
    "post_reset_production_rate_recovery",
)
MAX_PREFIXES = 8
MAX_TOTAL_TICKS = 25000


def audit_prefix_parity(spec):
    if (not isinstance(spec, dict) or set(spec) != {"scenario", "prefix_times"}):
        raise ValueError("Expected exact scenario and prefix_times")
    scenario, requested = spec["scenario"], spec["prefix_times"]
    if (not isinstance(scenario, dict) or "duration" not in scenario or "step" not in scenario
            or not isinstance(requested, list) or not 1 <= len(requested) <= MAX_PREFIXES):
        raise ValueError("Invalid prefix audit request")
    duration, step = amount(scenario["duration"]), amount(scenario["step"])
    if not step or duration % step:
        raise ValueError("Scenario duration must be positive-tick aligned")
    prefixes = [amount(value) for value in requested]
    if (prefixes != sorted(set(prefixes)) or
            any(t > duration or t % step for t in prefixes)):
        raise ValueError("Prefixes must be sorted, unique, tick-aligned and in horizon")
    total_fixed_ticks = sum(int(t / step) + 1 for t in prefixes)
    if total_fixed_ticks > MAX_TOTAL_TICKS:
        raise ValueError("Fixed-tick prefix comparison budget exceeded")
    trials = []
    for prefix in prefixes:
        trimmed = deepcopy(scenario)
        trimmed["duration"] = str(prefix)
        for field in ("reset_schedule", "manual_action_schedule",
                      "speed_upgrade_schedule", "checkpoint_times"):
            if field in trimmed:
                rows = trimmed[field]
                if not isinstance(rows, list):
                    raise ValueError("Invalid schedule or checkpoint list")
                if field == "checkpoint_times":
                    trimmed[field] = [x for x in rows if amount(x) <= prefix]
                else:
                    trimmed[field] = [x for x in rows if amount(x["time"]) <= prefix]
        trimmed.pop("max_evaluations", None)
        trimmed["max_ticks"] = max(1, int(prefix / step))
        fixed = evaluate_structural_scenario({**trimmed, "accelerated": False})
        fast = evaluate_structural_scenario({
            **trimmed, "accelerated": True,
            "max_evaluations": max(1, int(prefix / step) + 1),
        })
        differences = {
            key: {"fixed": fixed.get(key), "hybrid": fast.get(key)}
            for key in COMPARE_FIELDS
            if fixed.get(key) != fast.get(key)
        }
        if "automation_speed_levels" in fixed or "automation_speed_levels" in fast:
            for key in ("automation_speed_levels", "automation_speed_purchases",
                        "automation_speed_attempts", "automatic_purchased_levels"):
                if fixed.get(key) != fast.get(key):
                    differences[key] = {"fixed": fixed.get(key), "hybrid": fast.get(key)}
        trials.append({
            "prefix_game_seconds": prefix,
            "match": not differences,
            "differences": differences,
            "fixed_evaluations": fixed["tick_evaluations"],
            "hybrid_evaluations": fast["tick_evaluations"],
            "fixed_ticks_avoided": fast["fixed_ticks_avoided"],
            "event_count": fixed["event_count"],
        })
    return {
        "status": "representative_synthetic_prefix_comparison",
        "all_prefixes_match": all(row["match"] for row in trials),
        "prefixes": trials, "total_fixed_evaluations_reserved": total_fixed_ticks,
        "full_horizon_checked": prefixes[-1] == duration,
        "derived_interval_metrics_not_compared": ["post_reset_credited_rate_recovery"],
        "original_game_parity_verified": False,
        "automatic_balance_ready": False,
        "caveat": "Only compared synthetic model prefixes. Unsampled intervals "
                  "and any long full horizon not included remain unverified. "
                  "Accepted-credit interval averages may depend on jump partition "
                  "and are not exact parity channels. A match does not establish "
                  "parity with source games.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"),
                      parse_float=Decimal)
    data = json.dumps(audit_prefix_parity(spec), default=_json_safe,
                      ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
