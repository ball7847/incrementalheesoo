"""Bounded exact-target timing windows for multiple user-economy policies.

Unlike deadline-only robustness, early arrivals can fail a pacing target.
Finite grid search only; no original-game certification or global optimum.
"""
from decimal import Decimal, ROUND_CEILING
from copy import deepcopy

from .grid import design_grid, apply_candidate
from .policy_portfolio import policy_portfolio
from .model import amount, integer


def target_window_design(config, goals, variations, policies, *, tolerance,
                         max_candidates=36, max_total_ticks=240000,
                         verify_half_step=False):
    """Fit absolute time windows for all goals AND all named policies.

    tolerance: common nonnegative relative timing tolerance: e.g. .1 means
    t must be within [0.9*target,1.1*target], never only before deadline.
    """
    tol = amount(tolerance)
    if tol > 1:
        raise ValueError("Relative target timing tolerance must be at most 1")
    integer(max_candidates, 1)
    integer(max_total_ticks, 1)
    if max_candidates > 36 or max_total_ticks > 240000:
        raise ValueError("Maximum 36 candidates and 240000 simulated ticks")
    if not isinstance(policies, list) or not 2 <= len(policies) <= 4:
        raise ValueError("Specify two to four candidate policies")
    if not isinstance(goals, dict) or not 1 <= len(goals) <= 12:
        raise ValueError("Specify 1 to 12 event goals")
    if not isinstance(variations, dict) or not 2 <= len(variations) <= 3:
        raise ValueError("Specify 2 to 3 economic parameter axes")
    count = 1
    for axis in variations.values():
        if not isinstance(axis, (tuple, list)) or len(axis) != 3:
            raise ValueError("Axis requires low, high, number of samples")
        integer(axis[2], 2)
        count *= axis[2]
    if count > max_candidates:
        raise ValueError("Candidate budget exceeded")
    duration = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    if not step:
        raise ValueError("Simulation step must be positive")
    per_run = int((duration / step).to_integral_value(rounding=ROUND_CEILING)) + 1
    half_run = (int((duration / (step / 2)).to_integral_value(rounding=ROUND_CEILING)) + 1
                if verify_half_step else 0)
    estimated = count * (1 + len(policies)) * per_run + count * len(policies) * half_run
    if estimated > max_total_ticks:
        raise ValueError(f"Estimated {estimated} ticks exceed limit {max_total_ticks}")

    # Reuse validated economic axes/event contracts; its default-policy scores
    # do NOT determine the winner for target-window policy robustness.
    grid = design_grid(config, goals, variations, max_candidates=max_candidates)
    desired = {name: amount(value) for name, value in goals.items()}
    rows = []
    for candidate in grid["candidates"]:
        values = candidate["values"]
        economy = apply_candidate(config, values)
        portfolio = policy_portfolio(economy, policies, goals)
        cases = {}
        all_observed = True
        all_in_window = True
        worst_error = Decimal(0)
        for row in portfolio["policies"]:
            name = row["name"]
            events = row["goal_times"]
            errors = {goal: (abs(t - desired[goal]) / desired[goal] if t is not None else None)
                      for goal, t in events.items()}
            observed = all(value is not None for value in errors.values())
            in_window = observed and all(error <= tol for error in errors.values())
            all_observed = all_observed and observed
            all_in_window = all_in_window and in_window
            if observed:
                worst_error = max(worst_error, *errors.values())
            cases[name] = {
                "times": events, "relative_absolute_errors": errors,
                "observed_all": observed, "within_target_windows": in_window,
            }
        if not all_observed:
            worst_error = None
        half_cases = None
        all_half_in_window = None
        if verify_half_step:
            refined = deepcopy(economy)
            refined["simulation"]["step"] = step / 2
            half_portfolio = policy_portfolio(refined, policies, goals)
            half_cases = {}
            all_half_in_window = True
            for row in half_portfolio["policies"]:
                original_times = cases[row["name"]]["times"]
                times = row["goal_times"]
                errors = {goal: (abs(t - desired[goal]) / desired[goal] if t is not None else None)
                          for goal, t in times.items()}
                valid = all(error is not None and error <= tol for error in errors.values())
                all_half_in_window = all_half_in_window and valid
                half_cases[row["name"]] = {
                    "times": times, "relative_absolute_errors": errors,
                    "within_target_windows": valid,
                    "tick_disagreement_seconds": {
                        goal: (abs(times[goal] - original_times[goal])
                               if times[goal] is not None and original_times[goal] is not None
                               else None)
                        for goal in desired
                    },
                }
        rows.append({
            "values": values,
            "all_policies_observed": all_observed,
            "all_policies_within_target_windows": all_in_window,
            "all_half_step_policies_within_target_windows": all_half_in_window,
            "worst_policy_goal_relative_absolute_error": worst_error,
            "policy_results": cases, "half_step_policy_results": half_cases,
        })
    paths = tuple(variations)
    ranked = sorted(rows, key=lambda row: (
        not row["all_policies_within_target_windows"],
        (verify_half_step and not row["all_half_step_policies_within_target_windows"]),
        not row["all_policies_observed"],
        row["worst_policy_goal_relative_absolute_error"]
        if row["worst_policy_goal_relative_absolute_error"] is not None else Decimal("Infinity"),
        tuple(row["values"][path] for path in paths),
    ))
    qualified = [row for row in ranked
                 if row["all_policies_within_target_windows"]
                 and (not verify_half_step or row["all_half_step_policies_within_target_windows"])]
    return {
        "target_times_game_seconds": desired, "relative_tolerance": tol,
        "target_windows_game_seconds": {
            goal: {"lower": value * (1 - tol), "upper": value * (1 + tol)}
            for goal, value in desired.items()
        },
        "parameter_axes": grid["axes"], "candidate_count": len(ranked),
        "policy_names": [row["name"] for row in portfolio["policies"]],
        "estimated_max_total_ticks": estimated,
        "half_step_verified": verify_half_step,
        "qualified_candidate_count": len(qualified),
        "best_qualified_sample": qualified[0] if qualified else None,
        "best_sample": ranked[0], "candidates": ranked,
        "ranking_rule": "all policy targets inside two-sided time windows; optional half-step; worst normalized error",
        "original_runtime_verified": False,
        "global_optimality_proven": False,
        "automatic_balance_ready": False,
    }
