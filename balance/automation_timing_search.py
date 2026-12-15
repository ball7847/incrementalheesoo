"""Finite hypothetical automation price search for separately timed lifecycle goals.

Uses only explicit user candidate costs, never source-game guesses.
"""
from copy import deepcopy
from decimal import Decimal

from .model import amount, build_model
from .automation_lifecycle_runtime import run_automation_lifecycle
from .structural_lifecycle import build_structure


def _evaluate_scenario(scenario):
    # The timing search only needs the canonical fixed-tick runtime and does
    # not depend on the separate optional reporting CLI being installed.
    economy = build_model(scenario["economy"])
    structure = build_structure(
        scenario["structure"],
        currencies=list(economy.currencies), actions=list(economy.actions))
    run = run_automation_lifecycle(
        economy, structure, scenario["duration"], scenario["step"],
        reset_schedule=scenario.get("reset_schedule"),
        auto_purchase=scenario.get("auto_purchase", True),
        auto_activate=scenario.get("auto_activate", True))
    first = {}
    for event in run["events"]:
        first.setdefault(event["type"], {}).setdefault(event["id"], event["time"])
    return {"first_event_times_by_type": first, "final_state": run["state"]}


def recommend_automation_timing(spec):
    allowed = {"scenario", "automation_id", "cost_currency", "cost_candidates",
               "activation_target", "effect_target",
               "activation_tolerance", "effect_tolerance"}
    if not isinstance(spec, dict) or set(spec) != allowed:
        raise ValueError("Provide all explicit automation goal fields")
    base = spec["scenario"]
    if not isinstance(base, dict) or "structure" not in base:
        raise ValueError("Missing hypothetical structural scenario")
    automations = base["structure"].get("automations", {})
    ident, currency = spec["automation_id"], spec["cost_currency"]
    if ident not in automations or currency not in automations[ident]["cost"]:
        raise ValueError("Unknown automation or candidate cost currency")
    candidates = spec["cost_candidates"]
    if not isinstance(candidates, list) or not 1 <= len(candidates) <= 30:
        raise ValueError("Provide between 1 and 30 candidate costs")
    prices = [amount(v) for v in candidates]
    if len(set(prices)) != len(prices) or any(v <= 0 for v in prices):
        raise ValueError("Candidate costs must be unique and positive")
    activation_target = amount(spec["activation_target"])
    effect_target = amount(spec["effect_target"])
    activation_tolerance = amount(spec["activation_tolerance"])
    effect_tolerance = amount(spec["effect_tolerance"])
    if activation_target > effect_target:
        raise ValueError("Activation target cannot follow first-effect target")
    reference = _evaluate_scenario(base)
    goal_rows = []
    for cost_value in prices:
        variant = deepcopy(base)
        variant["structure"]["automations"][ident]["cost"][currency] = str(cost_value)
        result = _evaluate_scenario(variant)
        events = result["first_event_times_by_type"]
        def first(kind):
            return events.get(kind, {}).get(ident)
        unlock, purchase, activation, effect = (
            first("automation_unlock"), first("automation_purchase"),
            first("automation_activation"), first("automatic_action"))
        match = (
            activation is not None and effect is not None
            and abs(activation - activation_target) <= activation_tolerance
            and abs(effect - effect_target) <= effect_tolerance
        )
        before = reference["final_state"]
        after = result["final_state"]
        goal_rows.append({
            "candidate_cost": str(cost_value),
            "unlock_seconds": unlock,
            "purchase_seconds": purchase,
            "activation_seconds": activation,
            "first_effect_seconds": effect,
            "activation_not_observed": activation is None,
            "effect_not_observed": effect is None,
            "qualifies_both_timing_windows": match,
            "combined_absolute_time_error": (
                abs(activation - activation_target) +
                abs(effect - effect_target) if activation is not None
                and effect is not None else None
            ),
            "final_balance_delta_vs_base": {
                key: after["balances"][key] - before["balances"][key]
                for key in before["balances"]
            },
            "final_action_level_delta_vs_base": {
                key: after["action_levels"][key] - before["action_levels"][key]
                for key in before["action_levels"]
            },
        })
    qualified = [row for row in goal_rows if row["qualifies_both_timing_windows"]]
    qualified.sort(key=lambda row: (row["combined_absolute_time_error"],
                                    Decimal(row["candidate_cost"])))
    return {
        "status": ("qualified_hypothetical_candidate" if qualified
                   else "no_qualified_candidate"),
        "automation_id": ident,
        "cost_currency": currency,
        "activation_target_seconds": activation_target,
        "effect_target_seconds": effect_target,
        "activation_tolerance_seconds": activation_tolerance,
        "effect_tolerance_seconds": effect_tolerance,
        "base_cost": str(amount(automations[ident]["cost"][currency])),
        "recommended_cost": qualified[0]["candidate_cost"] if qualified else None,
        "candidate_results": goal_rows,
        "original_game_parity_verified": False,
        "new_content_user_approved": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Finite cost-only search on one explicitly supplied synthetic "
            "automation with fixed-tick policies, not global multi-layer "
            "balancing or original source timing; no game rules are modified."
        ),
    }
