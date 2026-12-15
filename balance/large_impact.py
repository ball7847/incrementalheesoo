"""Bounded, multi-policy full-economy change impact audit.

Every configured action participates in the *same* Decimal simulation, including
cross-currency costs, milestone prerequisites, prestige and multiplicative effects.
This is a scenario comparator, not a proof of optimization or source parity.
"""
from collections import Counter
from copy import deepcopy
from decimal import Decimal, ROUND_CEILING

from .experiments import configured_run, replace_number
from .goal_events import goal_times, validate_goal
from .model import amount, build_model, integer

_POLICY_KEYS = frozenset({
    "mode", "priority", "activate_at", "requires", "manual_interval",
    "max_per_step", "action_earliest_at",
})
_ALLOWED_POINTERS = ("/actions/", "/currencies/", "/milestones/",
                     "/prestiges/", "/boost_by_balance/")


def _evaluate(config, policy, goals, checkpoints, tracked_currency):
    case = deepcopy(config)
    name = policy["name"]
    case["simulation"]["policy"] = {
        **case["simulation"].get("policy", {}),
        **{key: value for key, value in policy.items() if key != "name"},
    }
    outcome = configured_run(case, record_samples=True)
    goal_definitions = {label: validate_goal(case, label) for label in goals}
    times = goal_times(outcome, goal_definitions)
    events = outcome["events"]
    purchases = [entry for entry in events if entry["type"] == "purchase"]
    counts = Counter(entry["id"] for entry in purchases)
    purchased = set(counts)
    first = {}
    last = {}
    for event in purchases:
        first.setdefault(event["id"], event["time"])
        last[event["id"]] = event["time"]
    samples = {entry["time"]: entry for entry in outcome["samples"]}
    checkpoints_out = {
        str(at): {
            "balance": samples[at]["balances"][tracked_currency],
            "production_per_second": samples[at]["rates"][tracked_currency],
        } for at in checkpoints
    }
    purchased_actions = sorted(purchased)
    all_actions = set(case.get("actions", {}))
    return {
        "name": name,
        "goal_times": times,
        "checkpoint_metrics": checkpoints_out,
        "final_levels": outcome["levels"],
        "purchase_counts": {name: counts.get(name, 0) for name in sorted(all_actions)},
        "first_purchase_seconds": first,
        "last_purchase_seconds": last,
        "purchased_action_count": len(purchased_actions),
        "unbought_action_ids": sorted(all_actions - purchased),
        "purchase_events": len(purchases),
        "prestige_events": sum(event["type"] == "prestige" for event in events),
        "diagnostics": outcome["diagnostics"],
    }


def large_economy_impact(config, spec, *, max_actions=250,
                         max_total_ticks=240000):
    """Compare a complete user-economy baseline with limited change scenarios.

    Spec: policies 2..4, goals 1..12, comparison_currency, checkpoints_seconds,
    and scenarios 1..6. Each scenario has 1..12 numeric JSON Pointer changes.
    No heuristic asserts that an unbought action is dominated or useless.
    """
    if not isinstance(spec, dict) or set(spec) != {
            "policies", "goals", "comparison_currency", "checkpoints_seconds", "scenarios"}:
        raise ValueError("Impact specification needs policies, goals, comparison_currency, checkpoints_seconds, scenarios")
    model = build_model(config)
    integer(max_actions, 1)
    integer(max_total_ticks, 1)
    if max_actions > 500 or max_total_ticks > 500000:
        raise ValueError("Maximum 500 actions and 500000 estimated ticks")
    count = len(model.actions)
    if count > max_actions:
        raise ValueError(f"Economy has {count} actions; above declared limit {max_actions}")
    currency = spec["comparison_currency"]
    if not isinstance(currency, str) or currency not in model.currencies:
        raise ValueError("Unknown tracked currency")
    policies = spec["policies"]
    if not isinstance(policies, list) or not 2 <= len(policies) <= 4:
        raise ValueError("Specify two to four policies")
    names = set()
    for policy in policies:
        if (not isinstance(policy, dict)
                or set(policy) - _POLICY_KEYS - {"name"}
                or not isinstance(policy.get("name"), str)
                or not policy["name"].strip() or policy["name"] in names):
            raise ValueError("Policies require unique names and known policy settings")
        names.add(policy["name"])
    goals = spec["goals"]
    if not isinstance(goals, dict) or not 1 <= len(goals) <= 12:
        raise ValueError("Specify one to twelve goal events")
    for label, wanted in goals.items():
        validate_goal(config, label)
        if not 0 < amount(wanted) <= amount(config["simulation"]["duration"]):
            raise ValueError(f"Target time outside horizon: {label}")
    horizon, step = amount(config["simulation"]["duration"]), amount(config["simulation"]["step"])
    if not step:
        raise ValueError("Positive step required")
    checkpoints = spec["checkpoints_seconds"]
    if not isinstance(checkpoints, list) or not 1 <= len(checkpoints) <= 24:
        raise ValueError("Supply one to twenty-four checkpoints")
    checked = []
    for raw in checkpoints:
        at = amount(raw)
        if at > horizon or (at % step != 0 and at != horizon):
            raise ValueError("Checkpoint must lie on the actual simulation tick grid")
        checked.append(at)
    if checked != sorted(set(checked)):
        raise ValueError("Checkpoints must be strictly ordered and unique")
    scenarios = spec["scenarios"]
    if not isinstance(scenarios, list) or not 1 <= len(scenarios) <= 6:
        raise ValueError("Specify one to six changesets")
    seen = set()
    for scenario in scenarios:
        if not isinstance(scenario, dict) or set(scenario) != {"name", "changes"}:
            raise ValueError("Each scenario needs name and changes")
        name, changes = scenario["name"], scenario["changes"]
        if not isinstance(name, str) or not name.strip() or name in seen or name == "baseline":
            raise ValueError("Change scenarios must have distinct names")
        seen.add(name)
        if not isinstance(changes, dict) or not 1 <= len(changes) <= 12:
            raise ValueError("Use between one and twelve declared numeric changes")
        if any(not isinstance(path, str) or not path.startswith(_ALLOWED_POINTERS)
               for path in changes):
            raise ValueError("Only economy JSON Pointer fields may be changed")
    ticks_per_run = int((horizon / step).to_integral_value(rounding=ROUND_CEILING)) + 1
    planned_ticks = ticks_per_run * len(policies) * (len(scenarios) + 1)
    if planned_ticks > max_total_ticks:
        raise ValueError("Too many total simulated ticks")
    if count * planned_ticks > 8_000_000:
        raise ValueError("Action-times-ticks computation cap exceeded (8,000,000)")

    base = {policy["name"]: _evaluate(config, policy, goals, checked, currency)
            for policy in policies}
    cases = []
    for scenario in scenarios:
        variant = config
        differences = {}
        for path, proposed in scenario["changes"].items():
            try:
                before = config
                for part in path[1:].split("/"):
                    before = before[part.replace("~1", "/").replace("~0", "~")]
                previous = amount(before)
                variant = replace_number(variant, path, value=proposed)
                after = variant
                for part in path[1:].split("/"):
                    after = after[part.replace("~1", "/").replace("~0", "~")]
                current = amount(after)
            except (KeyError, TypeError, IndexError, ValueError) as error:
                raise ValueError(f"Invalid numeric model parameter: {path}") from error
            if current != amount(proposed):
                raise ValueError(f"New numeric value does not fit model schema: {path}")
            differences[path] = {
                "before": previous, "after": current, "delta": current - previous,
                "relative_change": (current - previous) / previous if previous else None,
            }
        build_model(variant)
        comparison = {}
        for policy in policies:
            name = policy["name"]
            old = base[name]
            new = _evaluate(variant, policy, goals, checked, currency)
            times = {goal: {
                "baseline": old["goal_times"][goal],
                "modified": new["goal_times"][goal],
                "delta_seconds": (
                    new["goal_times"][goal] - old["goal_times"][goal]
                    if new["goal_times"][goal] is not None and old["goal_times"][goal] is not None
                    else None),
                "target_seconds": amount(target),
                "target_absolute_error_seconds": (
                    abs(new["goal_times"][goal] - amount(target))
                    if new["goal_times"][goal] is not None else None),
            } for goal, target in goals.items()}
            metrics = {}
            for at in checked:
                key = str(at)
                old_point, new_point = old["checkpoint_metrics"][key], new["checkpoint_metrics"][key]
                metrics[key] = {
                    field: {"baseline": old_point[field], "modified": new_point[field],
                            "delta": new_point[field] - old_point[field]}
                    for field in ("balance", "production_per_second")
                }
            purchased = {
                action: {
                    "before": old["purchase_counts"][action],
                    "after": new["purchase_counts"][action],
                    "delta": new["purchase_counts"][action] - old["purchase_counts"][action],
                    "first_before_seconds": old["first_purchase_seconds"].get(action),
                    "first_after_seconds": new["first_purchase_seconds"].get(action),
                    "first_purchase_delta_seconds": (
                        new["first_purchase_seconds"][action] - old["first_purchase_seconds"][action]
                        if action in new["first_purchase_seconds"]
                        and action in old["first_purchase_seconds"] else None),
                }
                for action in sorted(model.actions)
            }
            comparison[name] = {
                "goal_impact": times,
                "checkpoint_impact": metrics,
                "action_purchase_impact": purchased,
                "changed_purchase_action_ids": [
                    action for action, row in purchased.items()
                    if row["delta"] or row["first_purchase_delta_seconds"]],
                "baseline_unbought_action_ids": old["unbought_action_ids"],
                "modified_unbought_action_ids": new["unbought_action_ids"],
                "modified_purchase_event_count": new["purchase_events"],
                "modified_prestige_event_count": new["prestige_events"],
                "modified_diagnostics": new["diagnostics"],
            }
        cases.append({
            "name": scenario["name"], "parameter_changes": differences,
            "policies": comparison,
        })
    return {
        "status": "evaluated_full_model_scenarios",
        "action_count": count,
        "currency_count": len(model.currencies),
        "prestige_count": len(model.prestiges),
        "milestone_count": len(model.milestones),
        "policy_names": [policy["name"] for policy in policies],
        "tracked_currency": currency,
        "estimated_simulated_ticks": planned_ticks,
        "checkpoint_count": len(checked),
        "baseline": base,
        "scenarios": cases,
        "caveats": [
            "All results are from the provided abstract economy, not automatically an original game's runtime.",
            "Unbought does not imply useless; buying-policy choice affects outcomes.",
            "A candidate simulation is not optimization or proof of global best balance.",
            "Goal arrivals absent in a horizon remain null, never guessed.",
        ],
        "original_runtime_verified": False,
        "automatic_balance_ready": False,
        "global_optimality_proven": False,
    }
