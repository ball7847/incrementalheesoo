"""Recommend newly designed upgrades with a STATE unlock, price and multiplier.

The comparison runs all existing actions under each declared buying policy.
Source-game provenance is independent: original baseline evidence can be
checked separately and a modified original is never claimed to have run.
"""
from collections import Counter
from copy import deepcopy
from decimal import Decimal, ROUND_CEILING
from itertools import product

from .experiments import configured_run
from .goal_events import goal_times, validate_goal
from .model import amount, build_model, integer

_NEW = "__proposed_upgrade"
_UNLOCK = "__proposed_unlock"
_POLICY_FIELDS = frozenset({
    "mode", "priority", "activate_at", "requires", "manual_interval",
    "max_per_step", "action_earliest_at",
})


def _stamp(events, type_, identifier):
    return next((event["time"] for event in events
                 if event["type"] == type_ and event["id"] == identifier), None)


def _purchase_effects(events, actions):
    purchases = [event for event in events if event["type"] == "purchase"]
    counts = Counter(event["id"] for event in purchases)
    first = {}
    for event in purchases:
        first.setdefault(event["id"], event["time"])
    return {
        "purchase_counts": {key: counts[key] for key in actions},
        "first_purchase_seconds": {key: first.get(key) for key in actions},
    }


def _policy(config, policy, new_id=None, placement="last"):
    result = deepcopy(config)
    original = {
        **result["simulation"].get("policy", {}),
        **{k: v for k, v in policy.items() if k != "name"},
    }
    if new_id is not None:
        old = list(original.get("priority", ()))
        if new_id in old:
            raise ValueError("Proposed upgrade already exists in policy")
        original["priority"] = [new_id, *old] if placement == "first" else [*old, new_id]
    result["simulation"]["policy"] = original
    return result


def _build_variant(config, unlock, price, multiplier, target_currency, producer_target=None):
    proposed = deepcopy(config)
    if _NEW in proposed.get("actions", {}) or _UNLOCK in proposed.get("milestones", {}):
        raise ValueError("Reserved proposed ID collision")
    proposed.setdefault("milestones", {})[_UNLOCK] = deepcopy(unlock)
    proposed.setdefault("actions", {})[_NEW] = {
        "cost": {target_currency: price},
        "max_level": 1,
        **({"multiplier": {target_currency: multiplier}} if producer_target is None
           else {"boost_actions": {producer_target: multiplier}}),
        "requires": [_UNLOCK],
    }
    build_model(proposed)
    return proposed


def recommend_unlock_upgrade(config, spec, *, max_candidates=80,
                             max_total_ticks=240000):
    """Bounded joint search over unlock gates, prices and upgrade multipliers.

    Unlock gates use currency holding thresholds, or existing action counts.
    Observed unlock and purchase times are *policy-specific*. The model
    milestone is persistent once unlocked, even if the currency is later spent.
    """
    required = {
        "goal", "target_seconds", "relative_tolerance", "currency",
        "unlock_candidates", "prices", "multipliers", "policies",
        "purchase_insertion",
    }
    if not isinstance(spec, dict) or not required <= set(spec) or set(spec) - required - {
            "unlock_target_seconds", "purchase_target_seconds",
            "producer_targets", "effect_mode"}:
        raise ValueError("Requires goal, target_seconds, relative_tolerance, currency, unlock_candidates, prices, multipliers, policies, purchase_insertion")
    model = build_model(config)
    goal = spec["goal"]
    validated = validate_goal(config, goal)
    targets = spec["target_seconds"]
    policies = spec["policies"]
    if not isinstance(policies, list) or not 2 <= len(policies) <= 4:
        raise ValueError("Two to four policies required")
    if not isinstance(targets, dict) or set(targets) != {p.get("name") for p in policies if isinstance(p, dict)}:
        raise ValueError("Every policy needs its own target game seconds")
    names = set()
    for policy in policies:
        if (not isinstance(policy, dict) or set(policy) - _POLICY_FIELDS - {"name"}
                or not isinstance(policy.get("name"), str)
                or not policy["name"].strip() or policy["name"] in names):
            raise ValueError("Invalid or duplicate policy")
        names.add(policy["name"])
        if policy.get("mode", config["simulation"].get("policy", {}).get("mode", "priority")) == "idle":
            raise ValueError("Idle policy cannot buy proposed upgrades")
        if (policy.get("requires") is not None and
                policy["requires"] not in model.milestones):
            raise ValueError("Unknown policy activation milestone")
    if not isinstance(goal, str) or not goal:
        raise ValueError("Goal label required")
    duration = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    if not step:
        raise ValueError("Positive simulation step required")
    requested = {k: amount(v) for k, v in targets.items()}
    if any(t <= 0 or t > duration for t in requested.values()):
        raise ValueError("Target times must be positive inside horizon")
    tolerance = amount(spec["relative_tolerance"])
    if tolerance > 1:
        raise ValueError("Relative tolerance at most 1")
    timing_constraints = {}
    for field in ("unlock_target_seconds", "purchase_target_seconds"):
        if field not in spec:
            continue
        times = spec[field]
        if not isinstance(times, dict) or set(times) != names:
            raise ValueError(f"{field} must specify every named policy")
        parsed = {k: amount(v) for k, v in times.items()}
        if any(v > duration for v in parsed.values()):
            raise ValueError(f"{field} exceeds the simulation horizon")
        timing_constraints[field] = parsed
    currency = spec["currency"]
    if not isinstance(currency, str) or currency not in model.currencies:
        raise ValueError("Unknown upgrade price and multiplier currency")
    if spec["purchase_insertion"] not in {"first", "last"}:
        raise ValueError("Purchase insertion must be first or last")
    gates = spec["unlock_candidates"]
    prices = spec["prices"]
    multipliers = spec["multipliers"]
    if (not isinstance(gates, list) or not 1 <= len(gates) <= 12
            or not isinstance(prices, list) or not 1 <= len(prices) <= 12
            or not isinstance(multipliers, list) or not 1 <= len(multipliers) <= 12):
        raise ValueError("Bounded unlock, price and multiplier lists required")
    gates_checked = []
    for unlock in gates:
        if not isinstance(unlock, dict) or set(unlock) not in (
                {"currency", "threshold"}, {"action", "action_level"}):
            raise ValueError("Unlock candidate must use currency+threshold or action+action_level")
        gate = deepcopy(unlock)
        if "currency" in gate:
            if gate["currency"] not in model.currencies:
                raise ValueError("Unknown unlock currency")
            gate["threshold"] = amount(gate["threshold"])
            if gate["threshold"] <= 0:
                raise ValueError("Unlock holding threshold must be positive")
        else:
            if gate["action"] not in model.actions:
                raise ValueError("Unknown unlock producer")
            gate["action_level"] = integer(gate["action_level"], 1)
            producer = model.actions[gate["action"]]
            if producer.max_level is not None and gate["action_level"] > producer.max_level:
                raise ValueError("Unlock level exceeds producer maximum")
        gates_checked.append(gate)
    effect_mode = spec.get("effect_mode", "global_only")
    if effect_mode not in {"global_only", "targeted_only", "global_and_targeted"}:
        raise ValueError("Unknown upgrade effect mode")
    producer_targets = spec.get("producer_targets", [])
    if (not isinstance(producer_targets, list) or len(producer_targets) > 20
            or len(set(producer_targets)) != len(producer_targets)):
        raise ValueError("Producer target IDs must be a unique bounded list")
    for producer_id in producer_targets:
        if (not isinstance(producer_id, str) or producer_id not in model.actions
                or currency not in model.actions[producer_id].production):
            raise ValueError(f"Unknown or incompatible producer target: {producer_id}")
    if effect_mode == "targeted_only" and not producer_targets:
        raise ValueError("Targeted-only design needs producer targets")
    effect_targets = ([None] if effect_mode != "targeted_only" else []) + (
        producer_targets if effect_mode != "global_only" else [])
    costs = [amount(value) for value in prices]
    effects = [amount(value) for value in multipliers]
    if any(value <= 0 for value in costs) or any(value <= 1 for value in effects):
        raise ValueError("Price positive, multiplier strictly greater than 1")
    if len(set(costs)) != len(costs) or len(set(effects)) != len(effects):
        raise ValueError("Duplicate price or multiplier candidate")
    integer(max_candidates, 1)
    integer(max_total_ticks, 1)
    if max_candidates > 120 or max_total_ticks > 240000:
        raise ValueError("Candidate or tick budget too large")
    combinations = len(effect_targets)*len(gates_checked)*len(costs)*len(effects)
    if combinations > max_candidates:
        raise ValueError("Upgrade candidate grid exceeds budget")
    ticks_per_run = int((duration / step).to_integral_value(rounding=ROUND_CEILING)) + 1
    estimated = ticks_per_run * len(policies) * (combinations + 1)
    if estimated > max_total_ticks or (len(model.actions) + 1)*estimated > 10_000_000:
        raise ValueError("Upgrade search workload limit exceeded")

    baseline = {}
    baseline_purchase_usage = {}
    for policy in policies:
        name = policy["name"]
        case = _policy(config, policy)
        result = configured_run(case, record_samples=False)
        baseline[name] = goal_times(result, {goal: validated})[goal]
        baseline_purchase_usage[name] = _purchase_effects(result["events"], model.actions)

    rows = []
    for producer_target, gate, price, effect in product(effect_targets, gates_checked, costs, effects):
        variant = _build_variant(config, gate, price, effect, currency, producer_target)
        results = {}
        qualified = True
        observed_all = True
        worst_relative = Decimal(0)
        for policy in policies:
            name = policy["name"]
            case = _policy(variant, policy, _NEW, spec["purchase_insertion"])
            outcome = configured_run(case, record_samples=False)
            elapsed = goal_times(outcome, {goal: validated})[goal]
            current_usage = _purchase_effects(outcome["events"], model.actions)
            previous_usage = baseline_purchase_usage[name]
            purchase_impact = {}
            for action_id in model.actions:
                before_time = previous_usage["first_purchase_seconds"][action_id]
                after_time = current_usage["first_purchase_seconds"][action_id]
                original_count = previous_usage["purchase_counts"][action_id]
                modified_count = current_usage["purchase_counts"][action_id]
                purchase_impact[action_id] = {
                    "before_count": original_count,
                    "after_count": modified_count,
                    "count_delta": modified_count - original_count,
                    "first_before_seconds": before_time,
                    "first_after_seconds": after_time,
                    "first_delta_seconds": (
                        after_time - before_time
                        if before_time is not None and after_time is not None else None),
                }
            unlocked = _stamp(outcome["events"], "milestone", _UNLOCK)
            purchased = _stamp(outcome["events"], "purchase", _NEW)
            relative = abs(elapsed-requested[name])/requested[name] if elapsed is not None else None
            if relative is not None:
                worst_relative = max(worst_relative, relative)
            # A purchase after the milestone would not cause the target
            # pacing improvement and must not count as a usable proposal.
            complete = (elapsed is not None and unlocked is not None
                        and purchased is not None and unlocked <= purchased <= elapsed)
            observed_all = observed_all and complete
            within = complete and relative <= tolerance
            timing = {}
            for field, value in (("unlock_target_seconds", unlocked),
                                 ("purchase_target_seconds", purchased)):
                if field not in timing_constraints:
                    continue
                target_time = timing_constraints[field][name]
                absolute_error = abs(value - target_time) if value is not None else None
                # Time zero must be checked exactly; relative error is undefined there.
                timing_error = (absolute_error / target_time if target_time
                                else absolute_error) if absolute_error is not None else None
                timing_pass = (timing_error is not None and
                               (absolute_error == 0 if target_time == 0
                                else timing_error <= tolerance))
                timing[field] = {"target_seconds": target_time,
                                 "absolute_error_seconds": absolute_error,
                                 "relative_error": timing_error,
                                 "within_window": timing_pass}
                within = within and timing_pass
                if timing_error is not None:
                    worst_relative = max(worst_relative, timing_error)
            qualified = qualified and within
            results[name] = {
                "baseline_goal_seconds": baseline[name],
                "modified_goal_seconds": elapsed,
                "goal_delta_seconds": elapsed - baseline[name] if elapsed is not None and baseline[name] is not None else None,
                "target_seconds": requested[name],
                "goal_absolute_error_seconds": abs(elapsed-requested[name]) if elapsed is not None else None,
                "goal_relative_error": relative,
                "within_window": within,
                "timing_constraint_results": timing,
                "unlock_seconds": unlocked,
                "purchase_seconds": purchased,
                "unlock_to_purchase_seconds": purchased-unlocked if purchased is not None and unlocked is not None else None,
                "existing_action_purchase_impact": purchase_impact,
                "displaced_existing_action_ids": [
                    key for key, effect_row in purchase_impact.items()
                    if effect_row["count_delta"] or effect_row["first_delta_seconds"]],
                "purchase_event_count": sum(event["type"] == "purchase" for event in outcome["events"]),
                "prestige_event_count": sum(event["type"] == "prestige" for event in outcome["events"]),
            }
        rows.append({
            "unlock_condition": gate,
            "purchase_cost": {currency: price},
            "effect": {"multiplier": {currency: effect},
                       "target_producer": producer_target},
            "priority_placement": spec["purchase_insertion"],
            "policies": results,
            "all_policies_observed_unlock_purchase_and_goal": observed_all,
            "qualified": qualified,
            "worst_goal_relative_error": worst_relative if observed_all else None,
        })
    ranked = sorted(rows, key=lambda row: (
        not row["qualified"],
        row["worst_goal_relative_error"] if row["worst_goal_relative_error"] is not None else Decimal("Infinity"),
        row["purchase_cost"][currency],
        row["effect"]["multiplier"][currency],
        row["effect"]["target_producer"] or "",
        str(row["unlock_condition"]),
    ))
    winners = [r for r in ranked if r["qualified"]]
    return {
        "status": "qualified_new_upgrade" if winners else "no_qualified_new_upgrade",
        "scope": "new one-time global currency multiplier with state-based milestone unlock",
        "goal": goal,
        "baseline_goal_seconds_by_policy": baseline,
        "requested_target_seconds_by_policy": requested,
        "relative_tolerance": tolerance,
        "requested_unlock_purchase_targets": timing_constraints,
        "candidate_count": len(rows),
        "effect_modes_evaluated": (
            ["global_currency" if target is None else "producer:" + target
             for target in effect_targets]),
        "qualified_candidate_count": len(winners),
        "selected_upgrade": winners[0] if winners else None,
        "candidate_rankings": ranked,
        "estimated_tick_budget": estimated,
        "new_action_id": _NEW,
        "new_unlock_milestone_id": _UNLOCK,
        "original_runtime_verified_for_new_upgrade": False,
        "new_content_original_source_verified": False,
        "automatic_balance_ready": False,
        "global_optimality_proven": False,
    }


def materialize_selected_new_upgrade(config, proposal):
    """Export a hypothetical economy only for a fully qualified proposal.

    Uses the original baseline's default buying policy. Other policies are
    evaluation scenarios and are not embedded in this single exported config.
    """
    if not isinstance(proposal, dict) or proposal.get("qualified") is not True:
        raise ValueError("Only a qualified new upgrade may be materialized")
    price = proposal["purchase_cost"]
    multiplier = proposal["effect"]["multiplier"]
    if set(price) != set(multiplier) or len(price) != 1:
        raise ValueError("Unsupported upgrade materialization currency")
    currency = next(iter(price))
    variant = _build_variant(
        config, proposal["unlock_condition"], price[currency],
        multiplier[currency], currency, proposal["effect"].get("target_producer"))
    priority = list(variant["simulation"].setdefault("policy", {}).get("priority", ()))
    if _NEW in priority:
        raise ValueError("Proposed upgrade priority already exists")
    if proposal["priority_placement"] == "first":
        priority.insert(0, _NEW)
    elif proposal["priority_placement"] == "last":
        priority.append(_NEW)
    else:
        raise ValueError("Unknown proposed upgrade priority placement")
    variant["simulation"]["policy"]["priority"] = priority
    return variant
