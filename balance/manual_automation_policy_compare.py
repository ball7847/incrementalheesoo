"""Explicit-policy A/B/C comparison for synthetic structural gameplay.

No human optimality or elapsed active input time is inferred. Infeasible
exogenous prestige events are reported as ineligible, not fabricated.
"""
from decimal import Decimal
import json
import argparse
from pathlib import Path

from .model import build_model
from .structural_lifecycle import build_structure
from .automation_lifecycle_runtime import run_automation_lifecycle


def compare_manual_and_automation(spec):
    allowed = {"economy", "structure", "duration", "step",
               "manual_action_schedule", "reset_schedule",
               "max_ticks", "max_evaluations"}
    if (not isinstance(spec, dict)
            or set(spec) - allowed
            or not {"economy", "structure", "duration", "step",
                    "manual_action_schedule"} <= set(spec)):
        raise ValueError("Required: economy, structure, duration, step, manual schedule")
    economy = build_model(spec["economy"])
    structure = build_structure(
        spec["structure"], currencies=list(economy.currencies),
        actions=list(economy.actions))
    manual = spec["manual_action_schedule"]
    # No guessed player policy: manual_only and combined use exactly this
    # schedule. Other policies explicitly have zero manual attempts.
    policies = {
        "passive": ([], False),
        "manual_only": (manual, False),
        "automation_only": ([], True),
        "manual_and_automation": (manual, True),
    }
    scenarios = {}
    for label, (plan, with_auto) in policies.items():
        try:
            run = run_automation_lifecycle(
                economy, structure, spec["duration"], spec["step"],
                manual_action_schedule=plan,
                reset_schedule=spec.get("reset_schedule"),
                auto_purchase=with_auto,
                auto_activate=with_auto,
                accelerated=True,
                max_ticks=spec.get("max_ticks", 100000),
                max_evaluations=spec.get("max_evaluations", 100000),
            )
        except ValueError as exc:
            if str(exc) != "Event is locked":
                raise
            scenarios[label] = {
                "status": "ineligible_scheduled_prestige",
                "final_balances": None,
                "final_action_levels": None,
                "first_event_times": None,
                "event_count": None,
                "manual_attempts": None,
                "manual_purchases": None,
                "automatic_purchases": None,
                "diagnostic": "One or more explicit scheduled resets failed prerequisites",
            }
            continue
        first = {}
        for event in run["events"]:
            first.setdefault(event["type"], {})
            first[event["type"]].setdefault(event["id"], event["time"])
        scenarios[label] = {
            "status": "executed",
            "final_balances": run["state"]["balances"].copy(),
            "final_action_levels": run["state"]["action_levels"].copy(),
            "first_event_times": first,
            "event_count": len(run["events"]),
            "manual_attempts": sum(run["manual_attempts"].values()),
            "manual_purchases": sum(run["manual_purchases"].values()),
            "automatic_purchases": sum(run["executed_actions"].values()),
            "scheduled_resets": run["scheduled_reset_count"],
            "tick_evaluations": run["tick_evaluations"],
            "fixed_ticks_avoided": run["fixed_ticks_avoided"],
        }
    differences = {}
    for compared in ("passive", "automation_only", "manual_and_automation"):
        base, target = scenarios["manual_only"], scenarios[compared]
        if base["status"] == "executed" and target["status"] == "executed":
            differences[compared + "_minus_manual_only"] = {
                "balances": {
                    currency: target["final_balances"][currency] -
                    base["final_balances"][currency]
                    for currency in economy.currencies
                },
                "action_levels": {
                    action: target["final_action_levels"][action] -
                    base["final_action_levels"][action]
                    for action in economy.actions
                },
            }
        else:
            differences[compared + "_minus_manual_only"] = None
    return {
        "status": "synthetic_explicit_policy_comparison",
        "scenarios": scenarios,
        "relative_to_manual_only": differences,
        "manual_action_schedule_supplied": True,
        "observed_manual_input_seconds": None,
        "human_clicks_saved": None,
        "original_game_parity_verified": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Four declared policies, not optimal human strategies: passive, "
            "manual_only, automation_only, combined. Manual attempts are "
            "synthetic scheduled inputs, not observed human physical time. "
            "Locked prestige schedules are censored as ineligible. "
            "No real game duration or human time saving is inferred."
        ),
    }


def _serialize(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, set):
        return sorted(value)
    raise TypeError("Non-serializable result")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.spec.read_text(encoding="utf-8"), parse_float=Decimal)
    payload = json.dumps(compare_manual_and_automation(spec), default=_serialize,
                         ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
