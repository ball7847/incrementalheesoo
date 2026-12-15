"""Automation ablation audit: remove one hypothetical automation at a time.

Reports observed finite-horizon impact only; does not establish optimality.
"""
from copy import deepcopy
from decimal import Decimal

from .automation_lifecycle_runtime import run_automation_lifecycle
from .model import build_model
from .structural_lifecycle import build_structure


def audit_automation_ablation(spec):
    if not isinstance(spec, dict) or set(spec) != {
        "economy", "structure", "duration", "step",
    }:
        raise ValueError("Expected economy/structure/duration/step")
    economy = build_model(spec["economy"])
    source = spec["structure"]
    full = build_structure(source, currencies=list(economy.currencies),
                           actions=list(economy.actions))
    if not full["automations"]:
        raise ValueError("At least one automation is required")
    baseline = run_automation_lifecycle(
        economy, full, spec["duration"], spec["step"])
    results = {}
    for identifier in full["automations"]:
        variant = deepcopy(source)
        del variant["automations"][identifier]
        subset = build_structure(
            variant, currencies=list(economy.currencies),
            actions=list(economy.actions))
        removed = run_automation_lifecycle(
            economy, subset, spec["duration"], spec["step"])
        base_state, counter_state = baseline["state"], removed["state"]
        balance_delta = {
            key: base_state["balances"][key] - counter_state["balances"][key]
            for key in economy.currencies
        }
        level_delta = {
            key: base_state["action_levels"][key] - counter_state["action_levels"][key]
            for key in economy.actions
        }
        full_events = [ev for ev in baseline["events"] if ev["id"] == identifier]
        first = lambda event_type: next((
            ev["time"] for ev in full_events if ev["type"] == event_type), None)
        count = sum(ev["type"] == "automatic_action" for ev in full_events)
        paid = first("automation_purchase") is not None
        changed = any(balance_delta.values()) or any(level_delta.values())
        if not paid and count == 0 and not changed:
            classification = "unbought_and_no_observed_impact"
        elif paid and count == 0:
            classification = "purchased_but_no_action_within_horizon"
        elif changed:
            classification = "measurable_economic_difference"
        else:
            classification = "no_net_end_state_difference"
        results[identifier] = {
            "first_unlock": first("automation_unlock"),
            "first_purchase": first("automation_purchase"),
            "first_activation": first("automation_activation"),
            "first_effect": first("automatic_action"),
            "executions": count,
            "with_minus_without_balances": balance_delta,
            "with_minus_without_action_levels": level_delta,
            "classification": classification,
            "globally_optimal": None,
            "human_manual_time_saved": None,
        }
    return {
        "status": "synthetic_finite_horizon_automation_ablation",
        "ablations": results,
        "single_automation_removal_count": len(results),
        "original_game_parity_verified": False,
        "automatic_balance_ready": False,
        "note": (
            "Removing one automation changes its cost and competing purchase "
            "opportunities; this finite-horizon comparison is not causal "
            "proof of an optimal unlock rule or human time savings."
        ),
    }
