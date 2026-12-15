"""Bounded policy comparisons and post-reset production recovery for user economies.

This reuses the deterministic balance engine; it is not an independent original
game measurement, a human-play estimate or a global policy optimizer.
"""
from copy import deepcopy
from decimal import ROUND_CEILING

from .experiments import configured_run
from .goal_events import goal_times, validate_goal
from .model import amount, integer

_ALLOWED_POLICY_FIELDS = frozenset({
    "mode", "priority", "activate_at", "requires", "manual_interval", "max_per_step",
    "action_earliest_at"
})


def _production_recovery(result, prestige_id, currency_id, occurrence):
    """Rate recovery vs the last PREVIOUS grid sample, not an instantaneous pre-reset state."""
    resets = [event for event in result["events"]
              if event["type"] == "prestige" and event["id"] == prestige_id]
    if len(resets) < occurrence:
        return {"status": "reset_not_observed", "reset_time": None,
                "reference_time": None, "reference_rate": None,
                "recovery_time": None, "seconds_after_reset": None}

    reset_time = resets[occurrence - 1]["time"]
    samples = result["samples"]
    before = next((sample for sample in reversed(samples)
                   if sample["time"] < reset_time), None)
    if before is None:
        return {"status": "no_pre_reset_sample", "reset_time": reset_time,
                "reference_time": None, "reference_rate": None,
                "recovery_time": None, "seconds_after_reset": None}

    baseline = before["rates"][currency_id]
    recovered = next((sample for sample in samples
                      if sample["time"] >= reset_time
                      and sample["rates"][currency_id] >= baseline), None)
    time = recovered["time"] if recovered else None
    return {"status": "recovered" if recovered else "not_recovered_within_horizon",
            "reset_time": reset_time,
            "reference_time": before["time"],
            "reference_rate": baseline,
            "recovery_time": time,
            "seconds_after_reset": time - reset_time if time is not None else None}


def policy_portfolio(config, policies, goals, recovery=None):
    """Compare distinct policies from the same config and simulator settings.

    Policies is a list of dictionaries with a unique non-empty name and policy
    options. Goals are milestone labels or purchase/prestige#N expressions.
    """
    if not isinstance(policies, list) or not 2 <= len(policies) <= 6:
        raise ValueError("Specify 2 to 6 policies")
    if not isinstance(goals, dict) or not 1 <= len(goals) <= 12:
        raise ValueError("Specify 1 to 12 event or milestone goals")
    checked = {label: validate_goal(config, label) for label in goals}
    horizon = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    if step <= 0:
        raise ValueError("Simulation step must be positive")
    total_ticks = (int((horizon / step).to_integral_value(rounding=ROUND_CEILING)) + 1) * len(policies)
    if total_ticks > 120000:
        raise ValueError("Policy portfolio exceeds 120000 sampled ticks")
    for label, target in goals.items():
        target_time = amount(target)
        if target_time <= 0 or target_time > horizon:
            raise ValueError(f"Invalid goal time: {label}")

    recovery_spec = None
    if recovery is not None:
        if not isinstance(recovery, dict) or set(recovery) != {"prestige", "currency", "occurrence"}:
            raise ValueError("Recovery requires prestige, currency and occurrence")
        p, currency, occurrence = recovery["prestige"], recovery["currency"], recovery["occurrence"]
        if p not in config.get("prestiges", {}) or currency not in config.get("currencies", {}):
            raise ValueError("Unknown recovery prestige or currency")
        integer(occurrence, 1)
        if occurrence > 50:
            raise ValueError("Maximum 50 reset occurrences")
        recovery_spec = (p, currency, occurrence)

    rows = []
    names = set()
    for definition in policies:
        if not isinstance(definition, dict):
            raise ValueError("Each policy must be an object")
        name = definition.get("name")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Policy names must be unique non-empty strings")
        if set(definition) - _ALLOWED_POLICY_FIELDS - {"name"}:
            raise ValueError(f"Unknown policy settings: {name}")
        names.add(name)
        case = deepcopy(config)
        case["simulation"]["policy"] = {
            **case["simulation"].get("policy", {}),
            **{key: value for key, value in definition.items() if key != "name"},
        }
        result = configured_run(case, record_samples=True)
        observed = goal_times(result, checked)
        event_counts = {}
        for event in result["events"]:
            if event["type"] in ("purchase", "prestige"):
                key = f'{event["type"]}:{event["id"]}'
                event_counts[key] = event_counts.get(key, 0) + 1
        prestige_events = {}
        for event in result["events"]:
            if event["type"] == "prestige":
                prestige_events.setdefault(event["id"], []).append(event["time"])
        prestige_cycle_intervals = {
            key: [
                {"from_occurrence": i + 1, "to_occurrence": i + 2,
                 "seconds": times[i + 1] - times[i]}
                for i in range(len(times) - 1)
            ]
            for key, times in prestige_events.items()
        }
        sampled_at = {sample["time"]: sample for sample in result["samples"]}
        goal_event_balances = {
            label: (sampled_at[at]["balances"].copy() if at is not None else None)
            for label, at in observed.items()
        }
        goal_event_rates = {
            label: (sampled_at[at]["rates"].copy() if at is not None else None)
            for label, at in observed.items()
        }
        terminal = result["samples"][-1]
        entry = {
            "name": name, "effective_policy": case["simulation"]["policy"],
            "goal_times": observed,
            "goal_event_balances": goal_event_balances,
            "goal_event_rates": goal_event_rates,
            "missing_goals": [key for key, value in observed.items() if value is None],
            "meets_all_deadlines": all(
                observed[key] is not None and observed[key] <= amount(target)
                for key, target in goals.items()),
            "final_balances": terminal["balances"],
            "final_rates": terminal["rates"],
            "transaction_counts": event_counts,
            "prestige_cycle_intervals_seconds": prestige_cycle_intervals,
            "diagnostics": result["diagnostics"],
        }
        if recovery_spec:
            entry["rate_recovery"] = _production_recovery(result, *recovery_spec)
        rows.append(entry)

    baseline = rows[0]
    for row in rows:
        row["goal_delta_vs_baseline_seconds"] = {
            label: (row["goal_times"][label] - baseline["goal_times"][label]
                    if row["goal_times"][label] is not None and baseline["goal_times"][label] is not None
                    else None)
            for label in checked
        }
    return {
        "policy_count": len(rows),
        "goals_seconds": {key: amount(time) for key, time in goals.items()},
        "goal_definitions": {
            label: {"type": kind, "id": identifier, "occurrence": index}
            for label, (kind, identifier, index) in checked.items()
        },
        "baseline_policy": rows[0]["name"],
        "recovery_scope": (
            {"prestige": recovery_spec[0], "currency": recovery_spec[1],
             "occurrence": recovery_spec[2],
             "reference": "last sampled production rate strictly before selected reset"}
            if recovery_spec else None
        ),
        "evaluated_ticks_upper_bound": total_ticks,
        "policies": rows,
        "original_runtime_verified": False,
        "automatic_balance_ready": False,
        "global_policy_optimality_proven": False,
    }
