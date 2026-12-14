"""Bounded multi-goal economy parameter sweep for a user-authored economy.

This is a design-space sampler, NOT a source-game calibration or guarantee of
global optimum. It evaluates every candidate under the same deterministic policy.
"""
from decimal import Decimal
from .experiments import configured_run, replace_number
from .model import amount, integer


def design_sweep(config, goals, parameter, lower, upper, *, samples=9, verify_half_step=False):
    """Return ranked candidate designs and timing diagnostics.

    goals: mapping of milestone id -> desired elapsed game seconds.
    For each candidate, the objective is sum(abs(t_i - goal_i) / goal_i).
    Non-arrivals are infeasible and are ranked after all complete arrivals.
    """
    if not 1 <= len(goals) <= 12:
        raise ValueError("Specify between one and twelve milestone targets")
    if len(parameter) < 2 or not parameter.startswith("/"):
        raise ValueError("Parameter must be an absolute JSON Pointer")
    integer(samples, 2)
    if samples > 101:
        raise ValueError("Maximum 101 sampled parameter values")
    lower, upper = amount(lower), amount(upper)
    if upper <= lower:
        raise ValueError("Expected lower < upper")
    milestones = config.get("milestones", {})
    horizon = amount(config["simulation"]["duration"])
    desired = {}
    for target, deadline in goals.items():
        if target not in milestones:
            raise ValueError(f"Unknown goal milestone: {target}")
        desired[target] = amount(deadline)
        if desired[target] <= 0 or desired[target] > horizon:
            raise ValueError(f"Goal time must be positive and within simulation duration: {target}")

    def evaluate(candidate, *, half_step=False):
        case = replace_number(config, parameter, value=candidate)
        if half_step:
            case["simulation"]["step"] = amount(case["simulation"]["step"]) / 2
        result = configured_run(case, record_samples=False)
        return {key: result["milestones"].get(key) for key in desired}

    entries = []
    for index in range(samples):
        value = lower + (upper - lower) * Decimal(index) / Decimal(samples - 1)
        achieved = evaluate(value)
        missing = [key for key in desired if achieved[key] is None]
        complete = not missing
        deviations = {
            key: (achieved[key] - expected if achieved[key] is not None else None)
            for key, expected in desired.items()
        }
        score = (sum((abs(deviations[key]) / expected for key, expected in desired.items()), Decimal(0))
                 if complete else None)
        all_by_deadline = complete and all(deviations[key] <= 0 for key in desired)
        candidate_result = {
            "value": value,
            "times": achieved,
            "deviations_seconds": deviations,
            "missing_targets": missing,
            "complete": complete,
            "meets_all_deadlines": all_by_deadline,
            "normalized_absolute_timing_error": score,
        }
        if verify_half_step:
            refined = evaluate(value, half_step=True)
            candidate_result["half_step_times"] = refined
            candidate_result["tick_disagreement_seconds"] = {
                key: (abs(achieved[key] - refined[key])
                      if achieved[key] is not None and refined[key] is not None else None)
                for key in desired
            }
            candidate_result["half_step_meets_all_deadlines"] = all(
                refined[key] is not None and refined[key] <= desired[key] for key in desired
            )
        entries.append(candidate_result)

    # Complete paths first, then smallest timing error. Missing events are NOT zero.
    ranked = sorted(entries, key=lambda row: (
        not row["complete"],
        row["normalized_absolute_timing_error"] if row["complete"] else Decimal("Infinity"),
        row["value"],
    ))
    return {
        "parameter": parameter,
        "bounds": [lower, upper],
        "samples": samples,
        "goals_seconds": desired,
        "duration_seconds": horizon,
        "original_runtime_verified": False,
        "global_optimum_proven": False,
        "automatic_balance_ready": False,
        "ranking_rule": "complete targets first, then sum(abs(observed-target)/target); sampled range only",
        "best_sample": ranked[0],
        "candidates": ranked,
    }
