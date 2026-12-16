"""Bounded three-axis / multi-stage synthetic growth pacing design.

One optional production-rate axis and two to three independent *existing*
currency threshold gates are varied jointly, then simulated in one portfolio.
This is only a user-scoped synthetic design space, not source-game inference.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
from itertools import product
import json
from pathlib import Path

from .goal_guided_design_brief import (
    _read_rate, _read_gate, _change_rate, _change_gate, _observations,
    PORTFOLIO_FIELDS,
)
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe

MAX_COMBINATIONS = 12


def tune_multistage_growth(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio", "tuning"}:
        raise ValueError("Expected exact portfolio and tuning")
    portfolio, tuning = spec["portfolio"], spec["tuning"]
    if (not isinstance(portfolio, dict)
            or not {"scenario", "policies", "goals", "terminal_currency"} <= set(portfolio)
            or set(portfolio) - PORTFOLIO_FIELDS):
        raise ValueError("Provide bounded portfolio with no prebuilt candidates")
    if (not isinstance(tuning, dict) or set(tuning) - {"rate", "gates"}
            or "gates" not in tuning or not isinstance(tuning["gates"], list)
            or not 2 <= len(tuning["gates"]) <= 3):
        raise ValueError("Specify two or three existing independent progression gates")
    scenario = portfolio.get("scenario")
    if (not isinstance(scenario, dict)
            or not isinstance(scenario.get("economy"), dict)
            or not isinstance(scenario.get("structure"), dict)):
        raise ValueError("Missing economy or structural base")
    rate = _read_rate(scenario, tuning["rate"]) if "rate" in tuning else None
    gates = [_read_gate(scenario, item) for item in tuning["gates"]]
    keys = [(x["group"], x["id"]) for x in gates]
    if len(set(keys)) != len(keys):
        raise ValueError("Gate axes must address separate structural definitions")
    axes = [r["values"] for r in gates]
    rate_values = rate["values"] if rate else [Decimal(1)]
    candidate_space = len(rate_values)
    for values in axes:
        candidate_space *= len(values)
    if candidate_space > MAX_COMBINATIONS:
        raise ValueError("Multi-stage Cartesian grid budget exceeded")
    variants, details = [], {}
    for indices in product(range(len(rate_values)), *[range(len(g["values"])) for g in gates]):
        factor = rate_values[indices[0]]
        chosen = [gate["values"][index] for gate, index in zip(gates, indices[1:])]
        changes = []
        if rate and factor != 1:
            changes.append(_change_rate(scenario, rate, factor))
        changes.extend(_change_gate(scenario, gate, value)
                       for gate, value in zip(gates, chosen) if value != gate["base"])
        if not changes:
            continue
        ident = "stage_" + "_".join(str(i + 1) for i in indices)
        variants.append({"id": ident, "changes": changes})
        details[ident] = {
            "rate_multiplier": factor if rate else None,
            "gate_thresholds": chosen,
            "changed_definition_count": len(changes),
        }
    if not variants:
        raise ValueError("Multi-stage grid contains no changed candidate")
    report = evaluate_design_portfolio({
        **deepcopy(portfolio), "candidates": variants, "ablate": False})
    baseline = {
        "rate_multiplier": Decimal(1) if rate else None,
        "gate_thresholds": [g["base"] for g in gates],
        "changed_definition_count": 0,
    }
    details["baseline"] = baseline
    rows = []
    for row in [report["baseline"], *report["candidate_results"]]:
        goals = _observations(row)
        rows.append({
            "id": row["id"], **details[row["id"]],
            "qualified": row["qualified"],
            "pareto_front": row["pareto_front"],
            "total_absolute_timing_error": row["total_absolute_timing_error"],
            "worst_policy_terminal_balance": row["worst_policy_terminal_balance"],
            "observed_goal_count": sum(x["observed"] is not None for x in goals),
            "total_goal_count": len(goals),
            "goals": goals,
            "policy_statuses": {name: policy["status"]
                                for name, policy in row["policies"].items()},
            # The candidate's reset/automation progression is part of the
            # pacing design, not just its final layer unlock timestamp.
            # Ineligible policies have null observations, never empty success.
            "reset_counts_by_policy": {
                name: (policy["reset_counts"] if policy["status"]=="executed" else None)
                for name, policy in row["policies"].items()},
            "automation_stage_observations_by_policy": {
                name: (list(policy["automation_lifecycle_stages"].values())
                       if policy["status"]=="executed" else None)
                for name, policy in row["policies"].items()},

        })
    qualified = [r for r in rows if r["qualified"]]
    least_edits = (min(qualified, key=lambda r: (
        r["changed_definition_count"], r["total_absolute_timing_error"],
        -r["worst_policy_terminal_balance"], r["id"]))["id"] if qualified else None)
    observed = [r for r in rows if r["total_absolute_timing_error"] is not None]
    nearest = (min(observed, key=lambda r: (
        r["total_absolute_timing_error"], r["changed_definition_count"],
        r["id"]))["id"] if observed else None)
    return {
        "status": "qualified_multistage_design" if report["recommended_id"]
                  is not None else "no_qualified_multistage_design",
        "comparison_scope": "one_common_synthetic_portfolio",
        "gate_targets": [x["target"] for x in gates],
        "rate_target": rate["target"] if rate else None,
        "grid_combinations_including_baseline": candidate_space,
        "evaluated_candidate_count_including_baseline": len(rows),
        "rows": rows,
        "recommended_id": report["recommended_id"],
        "least_edited_qualified_id": least_edits,
        "closest_fully_observed_id": nearest,
        "recommended_scenario": report["recommended_scenario"],
        "original_game_parity_verified": False,
        "real_world_timing_verified": False,
        "automatic_balance_ready": False,
        "user_approved": False, "applied": False,
        "caveat": (
            "Two or three separate user-declared existing currency gates "
            "and optionally one rate axis, at most twelve combinations in "
            "one synthetic goal-time portfolio. Unknown source mechanics "
            "are not inferred; policy/input schedule and clocks are declared. "
            "No source full parity, human playtime, global optimum or approval."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    raw = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    output = json.dumps(tune_multistage_growth(raw), default=_json_safe,
                        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
