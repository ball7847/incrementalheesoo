"""Two-dimensional, finite, hypothetical growth-structure design search.

Optimizes jointly declared paid-layer cost and milestone production multiplier
against observable event-time windows and terminal balance; no source-game
parity, action-time saving, or global optimality is claimed.
"""
from copy import deepcopy
from decimal import Decimal
from itertools import product

from .model import amount, build_model
from .structural_lifecycle import build_structure
from .automation_lifecycle_runtime import run_automation_lifecycle


def search_layer_milestone_pareto(spec):
    required = {
        "economy", "structure", "duration", "step",
        "layer_id", "layer_cost_currency", "layer_cost_candidates",
        "milestone_id", "milestone_multiplier_candidates",
        "timing_goals", "terminal_currency",
    }
    if not isinstance(spec, dict) or set(spec) != required:
        raise ValueError("Supply exactly the specified structural design fields")
    economy = build_model(spec["economy"])
    raw = spec["structure"]
    layers = raw.get("layers", {})
    milestones = raw.get("milestones", {})
    layer_id, milestone_id = spec["layer_id"], spec["milestone_id"]
    price_currency = spec["layer_cost_currency"]
    terminal_currency = spec["terminal_currency"]
    if (layer_id not in layers or milestone_id not in milestones
            or price_currency not in economy.currencies
            or terminal_currency not in economy.currencies):
        raise ValueError("Unknown structure or currency target")
    if price_currency not in layers[layer_id].get("cost", {}):
        raise ValueError("Selected layer has no price in this currency")
    effect = milestones[milestone_id].get("effect")
    if (not isinstance(effect, dict)
            or effect.get("type") != "production_multiplier"
            or effect.get("currency") not in economy.currencies):
        raise ValueError("Milestone needs declared production_multiplier effect")
    prices = spec["layer_cost_candidates"]
    multipliers = spec["milestone_multiplier_candidates"]
    if (not isinstance(prices, list) or not isinstance(multipliers, list)
            or not prices or not multipliers
            or len(prices) * len(multipliers) > 100):
        raise ValueError("Limit joint candidates to at most 100")
    prices = [amount(v) for v in prices]
    multipliers = [amount(v) for v in multipliers]
    if (len(set(prices)) != len(prices) or len(set(multipliers)) != len(multipliers)
            or any(x <= 0 for x in prices + multipliers)):
        raise ValueError("Costs and multipliers must be distinct and positive")
    goals = spec["timing_goals"]
    if not isinstance(goals, list) or not 1 <= len(goals) <= 6:
        raise ValueError("One to six timed goals must be declared")
    valid_types = {"milestone", "layer_unlock", "layer_purchase",
                   "automation_unlock", "automation_purchase",
                   "automation_activation", "automatic_action", "scheduled_reset"}
    normalized_goals = []
    for goal in goals:
        if (not isinstance(goal, dict)
                or set(goal) != {"type", "id", "target", "tolerance"}
                or goal["type"] not in valid_types
                or not isinstance(goal["id"], str) or not goal["id"]):
            raise ValueError("Invalid event time goal")
        normalized_goals.append({
            "type": goal["type"], "id": goal["id"],
            "target": amount(goal["target"]),
            "tolerance": amount(goal["tolerance"]),
        })
    duration, step = amount(spec["duration"]), amount(spec["step"])
    if not step or duration % step != 0:
        raise ValueError("Duration must be exactly tick-aligned")
    ticks = int(duration // step)
    if ticks * len(prices) * len(multipliers) > 300000:
        raise ValueError("Search evaluation budget exceeded")
    # Validate all base rules before changing any candidate.
    build_structure(raw, currencies=list(economy.currencies),
                    actions=list(economy.actions))
    rows = []
    for price, factor in product(prices, multipliers):
        variant = deepcopy(raw)
        variant["layers"][layer_id]["cost"][price_currency] = str(price)
        variant["milestones"][milestone_id]["effect"]["factor"] = str(factor)
        structure = build_structure(
            variant, currencies=list(economy.currencies),
            actions=list(economy.actions))
        if structure["resets"]:
            raise ValueError("Explicit reset_schedule is not specified for this search")
        run = run_automation_lifecycle(economy, structure, duration, step)
        first = {}
        for event in run["events"]:
            first.setdefault((event["type"], event["id"]), event["time"])
        errors = []
        observed = []
        all_qualified = True
        for goal in normalized_goals:
            actual = first.get((goal["type"], goal["id"]))
            matched = actual is not None and abs(actual - goal["target"]) <= goal["tolerance"]
            all_qualified &= matched
            observed.append({
                "type": goal["type"], "id": goal["id"],
                "target": goal["target"], "observed": actual,
                "tolerance": goal["tolerance"], "qualified": matched,
                "right_censored": actual is None,
            })
            errors.append(abs(actual - goal["target"]) if actual is not None else None)
        rows.append({
            "layer_price": str(price),
            "milestone_multiplier": str(factor),
            "goal_observations": observed,
            "all_goals_qualified": bool(all_qualified),
            "total_absolute_timing_error": (
                sum(errors, Decimal(0)) if all(x is not None for x in errors) else None),
            "terminal_balance": run["state"]["balances"][terminal_currency],
            "terminal_action_levels": run["state"]["action_levels"],
            "event_count": len(run["events"]),
            "pareto_front": False,
        })

    # Pareto set only among candidates satisfying every explicitly specified
    # time window. Minimize aggregate absolute time error; maximize final
    # observed currency balance. Unqualified/censored candidates are excluded.
    qualified = [r for r in rows if r["all_goals_qualified"]]
    for row in qualified:
        row["pareto_front"] = not any(
            other is not row
            and other["total_absolute_timing_error"] <= row["total_absolute_timing_error"]
            and other["terminal_balance"] >= row["terminal_balance"]
            and (other["total_absolute_timing_error"] < row["total_absolute_timing_error"]
                 or other["terminal_balance"] > row["terminal_balance"])
            for other in qualified
        )
    frontier = [r for r in qualified if r["pareto_front"]]
    frontier.sort(key=lambda r: (
        r["total_absolute_timing_error"], -r["terminal_balance"],
        Decimal(r["layer_price"]), Decimal(r["milestone_multiplier"])))
    return {
        "status": "qualified_hypothetical_frontier" if frontier else "no_qualified_candidate",
        "candidate_count": len(rows), "qualified_count": len(qualified),
        "frontier_count": len(frontier),
        "terminal_currency": terminal_currency,
        "recommended_candidate": (
            {"layer_price": frontier[0]["layer_price"],
             "milestone_multiplier": frontier[0]["milestone_multiplier"]}
            if frontier else None
        ),
        "candidate_results": rows,
        "original_game_parity_verified": False,
        "new_content_user_approved": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Only a bounded user-supplied two-dimensional grid is tested; "
            "Pareto ordering uses observed goal timing error and terminal "
            "balance. It is neither an original-game calibration nor proof "
            "of global economic or human-input optimality."
        ),
    }
