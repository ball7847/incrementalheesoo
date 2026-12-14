"""Finite, bounded multi-parameter design-space search.

Supports only user-authored economies. All candidates are independently simulated,
with observed non-arrivals explicitly recorded; no global optimum is inferred.
"""
from decimal import Decimal, ROUND_CEILING
from itertools import product

from .experiments import configured_run, replace_number
from .model import amount, integer
from .goal_events import validate_goal, goal_times


def apply_candidate(config, values):
    """Apply JSON pointers in a stable order; leave the original untouched."""
    current = config
    for pointer, value in values.items():
        current = replace_number(current, pointer, value=value)
    return current


def design_grid(config, goals, variations, *, verify_half_step=False, max_candidates=125):
    """Exhaustive finite grid of 2-3 adjustable numeric economic parameters.

    variations maps JSON Pointer -> (lower, upper, sample_count).
    Ranking: all milestones observed first, then normalized target-time error.
    """
    if not 1 <= len(goals) <= 12:
        raise ValueError("Specify between one and twelve milestone targets")
    if not 2 <= len(variations) <= 3:
        raise ValueError("Specify two or three distinct numeric parameters")
    integer(max_candidates, 1)
    if max_candidates > 625:
        raise ValueError("Maximum candidate budget is 625")
    horizon = amount(config["simulation"]["duration"])
    desired = {}
    validation = {}
    for milestone, time in goals.items():
        validation[milestone] = validate_goal(config, milestone)
        target = amount(time)
        if not 0 < target <= horizon:
            raise ValueError(f"Goal time outside positive simulation horizon: {milestone}")
        desired[milestone] = target

    axes = {}
    count = 1
    for pointer, spec in variations.items():
        if not isinstance(pointer, str) or not pointer.startswith("/") or len(pointer) < 2:
            raise ValueError("Parameter must be an absolute JSON Pointer")
        if not pointer.startswith(("/currencies/", "/actions/", "/milestones/", "/prestiges/", "/boost_by_balance/")):
            raise ValueError("Only economic parameters can be varied; simulation settings are fixed")
        if len(spec) != 3:
            raise ValueError("Each parameter requires (low, high, sample_count)")
        low, high, steps = spec
        low, high = amount(low), amount(high)
        integer(steps, 2)
        if high <= low:
            raise ValueError("Each parameter requires low < high")
        if steps > 25:
            raise ValueError("Maximum 25 values per parameter")
        count *= steps
        if count > max_candidates:
            raise ValueError(f"Candidate count {count} exceeds budget {max_candidates}")
        axes[pointer] = [low + (high - low) * Decimal(i) / Decimal(steps - 1)
                         for i in range(steps)]

    fixed_step = amount(config["simulation"]["step"])
    if fixed_step <= 0:
        raise ValueError("Simulation step must be positive")
    ticks_per_run = int((horizon / fixed_step).to_integral_value(rounding=ROUND_CEILING)) + 1
    total_tick_budget = count * ticks_per_run * (3 if verify_half_step else 1)
    if total_tick_budget > 5_000_000:
        raise ValueError(f"Estimated tick budget {total_tick_budget} exceeds 5000000")

    candidates = []
    paths = tuple(axes)
    for selection in product(*(axes[path] for path in paths)):
        values = dict(zip(paths, selection))
        case = apply_candidate(config, values)
        normal = configured_run(case, record_samples=False)
        observed = goal_times(normal, validation)
        missing = [key for key in desired if observed[key] is None]
        complete = not missing
        deviations = {key: (observed[key] - target if observed[key] is not None else None)
                      for key, target in desired.items()}
        score = (sum((abs(deviations[key]) / target for key, target in desired.items()), Decimal(0))
                 if complete else None)
        entry = {
            "values": values,
            "times": observed,
            "missing_targets": missing,
            "complete": complete,
            "deviations_seconds": deviations,
            "normalized_absolute_timing_error": score,
            "meets_all_deadlines": complete and all(deviations[key] <= 0 for key in desired),
        }
        if verify_half_step:
            case["simulation"]["step"] = amount(case["simulation"]["step"]) / 2
            refined = configured_run(case, record_samples=False)
            refined_times = goal_times(refined, validation)
            entry["half_step_times"] = refined_times
            entry["tick_disagreement_seconds"] = {
                key: (abs(observed[key] - refined_times[key])
                      if observed[key] is not None and refined_times[key] is not None else None)
                for key in desired
            }
            entry["half_step_meets_all_deadlines"] = all(
                refined_times[key] is not None and refined_times[key] <= target
                for key, target in desired.items()
            )
        candidates.append(entry)

    ranked = sorted(candidates, key=lambda row: (
        not row["complete"],
        row["normalized_absolute_timing_error"] if row["complete"] else Decimal("Infinity"),
        tuple(row["values"][key] for key in paths),
    ))
    return {
        "goals_seconds": desired,
        "goal_definitions": {key: {"type": kind, "id": ident, "occurrence": ordinal}
                             for key, (kind, ident, ordinal) in validation.items()},
        "parameters": paths,
        "axes": axes,
        "candidate_count": len(ranked),
        "estimated_max_total_ticks": total_tick_budget,
        "duration_seconds": horizon,
        "best_sample": ranked[0],
        "candidates": ranked,
        "ranking_rule": "all goals observed, minimum summed absolute normalized timing error, deterministic value tie-break",
        "original_runtime_verified": False,
        "global_optimum_proven": False,
        "automatic_balance_ready": False,
    }
