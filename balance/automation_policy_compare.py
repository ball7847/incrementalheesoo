"""Compare opt-in automation vs no purchase in the same synthetic economy.

These are two explicit deterministic policies, not mathematical optima or
observations of original browser games.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .automation_lifecycle_runtime import run_automation_lifecycle
from .engine import production
from .model import build_model
from .structural_lifecycle import build_structure


def compare_automation_policies(spec):
    if not isinstance(spec, dict) or set(spec) != {
        "economy", "structure", "duration", "step",
    }:
        raise ValueError("Requires economy, structure, duration and step exactly")
    economy = build_model(spec["economy"])
    structure = build_structure(
        spec["structure"],
        currencies=list(economy.currencies),
        actions=list(economy.actions),
    )
    scenarios = {}
    for name, purchase in (("without_automation", False), ("with_automation", True)):
        outcome = run_automation_lifecycle(
            economy, structure, spec["duration"], spec["step"],
            auto_purchase=purchase, auto_activate=purchase,
        )
        by_type = {}
        for event in outcome["events"]:
            by_type.setdefault(event["type"], {})
            by_type[event["type"]].setdefault(event["id"], event["time"])
        final_rates, _ = production(
            economy, outcome["state"]["balances"], outcome["state"]["action_levels"])
        scenarios[name] = {
            "first_event_times": by_type,
            "final_balances": outcome["state"]["balances"],
            "final_production_rates": final_rates,
            "final_action_levels": outcome["state"]["action_levels"],
            "automatic_action_count": sum(outcome["executed_actions"].values()),
            "trigger_attempts": outcome["trigger_attempts"],
            "events": outcome["events"],
        }
    baseline = scenarios["without_automation"]
    modified = scenarios["with_automation"]
    changes = {
        "balances": {
            key: modified["final_balances"][key] - baseline["final_balances"][key]
            for key in economy.currencies
        },
        "production_rates": {
            key: modified["final_production_rates"][key] - baseline["final_production_rates"][key]
            for key in economy.currencies
        },
        "action_levels": {
            key: modified["final_action_levels"][key] - baseline["final_action_levels"][key]
            for key in economy.actions
        },
    }
    automation_flags = {}
    for ident in structure["automations"]:
        activation = modified["first_event_times"].get("automation_activation", {}).get(ident)
        effect = modified["first_event_times"].get("automatic_action", {}).get(ident)
        automation_flags[ident] = {
            "unlock_at": modified["first_event_times"].get("automation_unlock", {}).get(ident),
            "purchase_at": modified["first_event_times"].get("automation_purchase", {}).get(ident),
            "activation_at": activation,
            "first_effect_at": effect,
            "executed_action_count": sum(
                1 for event in modified["events"]
                if event["id"] == ident and event["type"] == "automatic_action"),
            "no_effect_within_horizon": activation is not None and effect is None,
        }
    return {
        "status": "synthetic_fixed_tick_policy_comparison",
        "scenarios": scenarios,
        "with_minus_without": changes,
        "automation_lifecycle": automation_flags,
        "observed_manual_operations_saved": None,
        "goal_time_improvement": None,
        "original_game_parity_verified": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Without automation means no action purchases under this particular "
            "two-policy fixture, not a human manually optimizing purchases. "
            "No real-player action-time savings or optimality can be inferred."
        ),
    }


def _serialize(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, set):
        return sorted(value)
    raise TypeError(f"Unsupported JSON value: {type(value)}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.spec.read_text(encoding="utf-8"), parse_float=Decimal)
    payload = json.dumps(compare_automation_policies(spec), default=_serialize,
                         ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
