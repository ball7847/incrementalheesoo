"""JSON CLI for opt-in synthetic automation + explicit scheduled prestige.

Not a source-game interpreter. Unknown mechanics fail at model boundaries.
"""
from decimal import Decimal
import argparse
import json
from pathlib import Path

from .automation_lifecycle_runtime import run_automation_lifecycle
from .model import build_model
from .structural_lifecycle import build_structure


_ALLOWED = {"economy", "structure", "duration", "step",
            "reset_schedule", "auto_purchase", "auto_activate",
            "accelerated", "max_ticks", "max_evaluations", "checkpoint_times",
            "manual_action_schedule", "automatic_reset_policy",
            "speed_upgrade_schedule"}


def evaluate_structural_scenario(spec):
    if not isinstance(spec, dict) or set(spec) - _ALLOWED:
        raise ValueError("Unknown structural scenario settings")
    if not {"economy", "structure", "duration", "step"} <= set(spec):
        raise ValueError("economy, structure, duration and step are required")
    model = build_model(spec["economy"])
    structure = build_structure(spec["structure"],
                                currencies=list(model.currencies),
                                actions=list(model.actions))
    results = run_automation_lifecycle(
        model, structure, spec["duration"], spec["step"],
        reset_schedule=spec.get("reset_schedule"),
        auto_purchase=spec.get("auto_purchase", True),
        auto_activate=spec.get("auto_activate", True),
        accelerated=spec.get("accelerated", False),
        max_ticks=spec.get("max_ticks", 100000),
        max_evaluations=spec.get(
            "max_evaluations", 100000 if spec.get("accelerated") else None),
        checkpoint_times=spec.get("checkpoint_times"),
        manual_action_schedule=spec.get("manual_action_schedule"),
        automatic_reset_policy=spec.get("automatic_reset_policy"),
        speed_upgrade_schedule=spec.get("speed_upgrade_schedule"))
    first = {}
    for event in results["events"]:
        first.setdefault(event["type"], {})
        first[event["type"]].setdefault(event["id"], event["time"])
    final = results["state"]
    return {
        "status": "synthetic_fixed_tick_structural_scenario",
        "duration_game_seconds": results["duration"],
        "step_game_seconds": results["step"],
        "first_event_times_by_type": first,
        "event_count": len(results["events"]),
        "checkpoint_snapshots": results["checkpoint_snapshots"],
        "evaluation_mode": results["evaluation_mode"],
        "tick_evaluations": results["tick_evaluations"],
        "theoretical_fixed_tick_evaluations": results["theoretical_fixed_tick_evaluations"],
        "fixed_ticks_avoided": results["fixed_ticks_avoided"],
        "accelerated_jumps": results["accelerated_jumps"],
        "event_timeline": results["events"],
        "scheduled_reset_count": results["scheduled_reset_count"],
        "automatic_reset_count": results["automatic_reset_count"],
        "automatic_reset_counts": results["automatic_reset_counts"],
        "late_state_recheck_ticks": results["late_state_recheck_ticks"],
        "reset_counts": results["reset_counts"],
        "final_state": final,
        "automation_trigger_attempts": results["trigger_attempts"],
        "automatic_actions_executed": results["executed_actions"],
        "automatic_purchased_levels": results["automatic_purchased_levels"],
        "automation_speed_levels": results["automation_speed_levels"],
        "automation_speed_attempts": results["automation_speed_attempts"],
        "automation_speed_purchases": results["automation_speed_purchases"],
        "manual_action_attempts": results["manual_attempts"],
        "manual_action_purchases": results["manual_purchases"],
        "currency_ledger": results["currency_ledger"],
        "currency_conservation": results["currency_conservation"],
        "reset_transition_audits": results["reset_transition_audits"],
        "automation_lifecycle_stages": results["automation_lifecycle_stages"],
        "post_reset_action_recovery": results["post_reset_action_recovery"],
        "post_reset_production_rate_recovery": results["post_reset_production_rate_recovery"],
        "post_reset_credited_rate_recovery": results["post_reset_credited_rate_recovery"],
        "source_game_parity_verified": False,
        "real_time_or_manual_input_time_observed": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Opt-in hypothetical structure, not a reconstruction of any "
            "original full game's automation, layer, reset, offline or "
            "human-input timing. Unobserved events do not appear in first_event_times."
        ),
    }


def _json_safe(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, set):
        return sorted(value)
    raise TypeError(f"Unsupported JSON value type: {type(value)}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"),
                      parse_float=Decimal)
    report = evaluate_structural_scenario(spec)
    result = json.dumps(report, default=_json_safe,
                        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
