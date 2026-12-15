"""Budgeted coordinate search over many economic variables in a full economy.

Not an exhaustive combinatorial search. Each evaluated candidate is replayed
under every specified policy. Promotes only models within declared two-sided
time windows; changes are ranked by relative distance to their baseline.
"""
from copy import deepcopy
from decimal import Decimal, ROUND_CEILING

from .experiments import configured_run, replace_number
from .goal_events import goal_times, validate_goal
from .model import amount, build_model, integer
from .large_impact import large_economy_impact, _POLICY_KEYS, _ALLOWED_POINTERS


def _read(config, pointer):
    field = config
    for part in pointer[1:].split("/"):
        field = field[part.replace("~1", "/").replace("~0", "~")]
    return amount(field)


def _scenario(config, paths, values):
    case = config
    for pointer, value in zip(paths, values):
        case = replace_number(case, pointer, value=value)
    return case


def _policy_results(config, policies, definitions, requested, tolerance):
    results = {}
    missing = 0
    worst = Decimal(0)
    total = Decimal(0)
    qualified = True
    for policy in policies:
        case = deepcopy(config)
        case["simulation"]["policy"] = {
            **case["simulation"].get("policy", {}),
            **{k: value for k, value in policy.items() if k != "name"},
        }
        outcome = configured_run(case, record_samples=False)
        times = goal_times(outcome, definitions)
        rows = {}
        for goal, target in requested.items():
            observed = times[goal]
            if observed is None:
                missing += 1
                qualified = False
                rows[goal] = {"time": None, "absolute_error_seconds": None,
                              "relative_error": None, "within_window": False}
                continue
            error = abs(observed - target) / target
            worst = max(worst, error)
            total += error
            eligible = error <= tolerance
            qualified = qualified and eligible
            rows[goal] = {"time": observed, "absolute_error_seconds": abs(observed-target),
                          "relative_error": error, "within_window": eligible}
        results[policy["name"]] = rows
    return results, missing, worst, total, qualified


def coordinate_economy_search(config, specification, *, max_actions=250,
                              max_total_ticks=240000):
    """Search up to 30 numeric axes with fixed, deterministic stepwise passes.

    Baseline must appear in each axis. Candidate mutation is copy-on-write.
    Search greedily accepts only an improvement over current position; it can
    miss joint changes that are individually unhelpful. No global claim.
    """
    if not isinstance(specification, dict) or set(specification) != {
            "goals", "policies", "variations", "relative_tolerance",
            "max_rounds", "max_evaluations",
            "comparison_currency", "checkpoints_seconds"}:
        raise ValueError("Required: goals, policies, variations, relative_tolerance, max_rounds, max_evaluations, comparison_currency, checkpoints_seconds")
    model = build_model(config)
    integer(max_actions, 1)
    integer(max_total_ticks, 1)
    if max_actions > 500 or max_total_ticks > 500000 or len(model.actions) > max_actions:
        raise ValueError("Action count or simulation budget exceeded")
    policies = specification["policies"]
    if not isinstance(policies, list) or not 2 <= len(policies) <= 4:
        raise ValueError("Expected two to four named policies")
    names = set()
    for policy in policies:
        if (not isinstance(policy, dict) or set(policy) - _POLICY_KEYS - {"name"}
                or not isinstance(policy.get("name"), str)
                or not policy["name"].strip() or policy["name"] in names):
            raise ValueError("Invalid or duplicate policy name/field")
        names.add(policy["name"])
    raw_goals = specification["goals"]
    if not isinstance(raw_goals, dict) or not 1 <= len(raw_goals) <= 8:
        raise ValueError("Expected one to eight goal timing targets")
    definitions = {key: validate_goal(config, key) for key in raw_goals}
    duration, step = amount(config["simulation"]["duration"]), amount(config["simulation"]["step"])
    if not step:
        raise ValueError("Positive simulation step required")
    requested = {key: amount(val) for key, val in raw_goals.items()}
    if any(not 0 < t <= duration for t in requested.values()):
        raise ValueError("Goal time must fall within simulation horizon")
    tolerance = amount(specification["relative_tolerance"])
    if tolerance > 1:
        raise ValueError("Relative tolerance cannot exceed 1")
    axes = specification["variations"]
    if not isinstance(axes, dict) or not 2 <= len(axes) <= 30:
        raise ValueError("Specify between two and thirty adjustable numeric axes")
    paths = tuple(sorted(axes))
    source_values = []
    choices = []
    for pointer in paths:
        if not isinstance(pointer, str) or not pointer.startswith(_ALLOWED_POINTERS):
            raise ValueError("Only economic JSON Pointer numeric fields are tunable")
        raw = axes[pointer]
        if not isinstance(raw, list) or not 2 <= len(raw) <= 5:
            raise ValueError("Each axis requires two to five explicit numeric candidates")
        current = _read(config, pointer)
        values = tuple(amount(item) for item in raw)
        if len(set(values)) != len(values) or current not in values:
            raise ValueError("Axis must include original value and unique values")
        source_values.append(current)
        choices.append(values)
        for val in values:
            candidate = replace_number(config, pointer, value=val)
            if _read(candidate, pointer) != val:
                raise ValueError(f"Proposed number does not fit economic schema: {pointer}")
            build_model(candidate)
    rounds, max_evals = specification["max_rounds"], specification["max_evaluations"]
    integer(rounds, 1)
    integer(max_evals, 1)
    if rounds > 5 or max_evals > 160:
        raise ValueError("Search limited to 5 rounds and 160 distinct candidates")
    currency = specification["comparison_currency"]
    if not isinstance(currency, str) or currency not in model.currencies:
        raise ValueError("Unknown comparison currency")
    checkpoints = specification["checkpoints_seconds"]
    if not isinstance(checkpoints, list) or not 1 <= len(checkpoints) <= 24:
        raise ValueError("Expected 1-24 checkpoint times")
    at = [amount(entry) for entry in checkpoints]
    if at != sorted(set(at)) or any(point > duration or (point % step and point != duration)
                                   for point in at):
        raise ValueError("Checkpoints must be unique, ordered, and on simulation ticks")

    per_run = int((duration / step).to_integral_value(rounding=ROUND_CEILING)) + 1
    # Reserve one complete baseline plus at most max_evals-1 candidates.
    estimated = max_evals * len(policies) * per_run
    if estimated > max_total_ticks or len(model.actions) * estimated > 8_000_000:
        raise ValueError("Bounded candidate action-times-ticks budget exceeded")

    origin = tuple(source_values)
    cache = {}
    trajectory = []

    def evaluate(values):
        if values in cache:
            return cache[values]
        case = _scenario(config, paths, values)
        try:
            build_model(case)
            report, missing, worst, total, eligible = _policy_results(
                case, policies, definitions, requested, tolerance)
            change = sum((abs(new-old)/old if old else abs(new-old)
                          for new, old in zip(values, origin)), Decimal(0))
            scored = {
                "values": dict(zip(paths, values)),
                "policies": report,
                "qualified": eligible,
                "missing_goal_observations": missing,
                "worst_relative_error": worst if not missing else None,
                "sum_relative_error": total if not missing else None,
                "normalized_change": change,
            }
            # Unqualified candidates optimize missing count then actual error;
            # qualified candidates minimize numeric change then actual error.
            if eligible:
                order = (0, change, worst, total, values)
            else:
                order = (1, missing, worst if not missing else Decimal("Infinity"),
                         total, change, values)
            scored["ranking_key"] = order
        except (ValueError, ArithmeticError, ZeroDivisionError) as error:
            scored = {
                "values": dict(zip(paths, values)),
                "qualified": False, "missing_goal_observations": len(requested)*len(policies),
                "worst_relative_error": None,
                "sum_relative_error": None, "normalized_change": None,
                "policies": None, "invalid_reason": str(error),
                "ranking_key": (2, values),
            }
        cache[values] = scored
        return scored

    current = origin
    best = evaluate(current)
    for round_index in range(rounds):
        changed = False
        for dimension, axis in enumerate(choices):
            candidate = current
            winner = best
            for proposed in axis:
                if proposed == current[dimension]:
                    continue
                selection = tuple(proposed if pos == dimension else value
                                  for pos, value in enumerate(current))
                if selection not in cache and len(cache) >= max_evals:
                    break
                test = evaluate(selection)
                if test["ranking_key"] < winner["ranking_key"]:
                    candidate, winner = selection, test
            if candidate != current:
                trajectory.append({"round": round_index + 1,
                                   "pointer": paths[dimension],
                                   "from": current[dimension],
                                   "to": candidate[dimension],
                                   "qualified_after_move": winner["qualified"],
                                   "worst_relative_error_after_move": winner["worst_relative_error"]})
                current, best = candidate, winner
                changed = True
        if not changed or len(cache) >= max_evals:
            break

    qualified = best["qualified"]
    tuned = {
        pointer: {"original": before, "proposed": after,
                  "absolute_delta": after-before,
                  "relative_delta": (after-before)/before if before else None}
        for pointer, before, after in zip(paths, origin, current)
        if after != before
    }
    impact = None
    if tuned:
        report_spec = {
            "policies": policies, "goals": raw_goals,
            "comparison_currency": currency, "checkpoints_seconds": checkpoints,
            "scenarios": [{"name": "selected-coordinate-candidate",
                           "changes": {pointer: row["proposed"] for pointer, row in tuned.items()}}],
        }
        # A selected move may modify more than 12 axes, so audit only if the
        # full selected change set fits the explicit downstream report contract.
        if len(tuned) <= 12:
            impact = large_economy_impact(config, report_spec,
                                          max_actions=max_actions,
                                          max_total_ticks=max_total_ticks)
    return {
        "status": "qualified_sampled_candidate" if qualified else "no_qualified_sampled_candidate",
        "algorithm": "bounded deterministic coordinate descent, no exhaustive or global guarantee",
        "action_count": len(model.actions),
        "adjustable_axis_count": len(paths),
        "evaluated_candidate_count": len(cache),
        "candidate_limit": max_evals,
        "estimated_tick_reservation": estimated,
        "baseline": cache[origin],
        "selected": best if qualified else None,
        "best_attempt": best,
        "selected_numeric_changes": tuned if qualified else None,
        "selected_impact": impact if qualified else None,
        "accepted_move_trace": trajectory,
        "candidate_summaries": sorted(cache.values(), key=lambda item: item["ranking_key"]),
        "search_budget_reached": len(cache) >= max_evals,
        "model_only_not_source_runtime": True,
        "original_runtime_verified": False,
        "automatic_balance_ready": False,
        "global_optimality_proven": False,
    }
