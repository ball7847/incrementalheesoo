"""Joint two-axis synthetic pacing search over user-declared candidate values.

Rate and currency-gate adjustments are evaluated together across all declared
policies and timing goals. Only existing content is edited, not source rules.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
from itertools import product
import json
from pathlib import Path

from .model import amount, integer
from .goal_guided_rate_tuning import _rate_target
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe

MAX_COMBINATIONS = 12
ALLOWED = {"scenario", "policies", "goals", "terminal_currency",
           "accelerated", "max_evaluations_per_run"}
GATE_GROUPS = {"milestones", "layers", "automations", "resets"}


def tune_joint_growth(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio", "rate", "gate"}:
        raise ValueError("Expected exact portfolio, rate, and gate settings")
    portfolio, rate_input, gate_input = spec["portfolio"], spec["rate"], spec["gate"]
    if (not isinstance(portfolio, dict)
            or not {"scenario", "policies", "goals", "terminal_currency"} <= set(portfolio)
            or set(portfolio) - ALLOWED):
        raise ValueError("Expected portfolio without explicit candidates")
    if (not isinstance(rate_input, dict) or set(rate_input) != {"target", "multipliers"}
            or not isinstance(gate_input, dict) or set(gate_input) != {"target", "thresholds"}):
        raise ValueError("Expected two exact tuning axes")
    multipliers, thresholds = rate_input["multipliers"], gate_input["thresholds"]
    if (not isinstance(multipliers, list) or not isinstance(thresholds, list)
            or not multipliers or not thresholds
            or len(multipliers) * len(thresholds) > MAX_COMBINATIONS):
        raise ValueError("Joint rate x gate candidate budget exceeded")
    scenario = portfolio.get("scenario")
    if not isinstance(scenario, dict) or not isinstance(scenario.get("economy"), dict):
        raise ValueError("Missing economy")
    source, rate_field, rate_group, rate_id = _rate_target(
        scenario["economy"], rate_input["target"])
    original_rate = amount(source.get(rate_field, "0"))
    if original_rate <= 0:
        raise ValueError("Rate baseline must be positive")
    gate_target = gate_input["target"]
    if not isinstance(gate_target, dict) or set(gate_target) != {"group", "id", "condition_index"}:
        raise ValueError("Gate target requires group, id and condition_index")
    group, gate_id = gate_target["group"], gate_target["id"]
    index = integer(gate_target["condition_index"], 0)
    if (group not in GATE_GROUPS or not isinstance(gate_id, str) or not gate_id
            or not isinstance(scenario.get("structure"), dict)
            or not isinstance(scenario["structure"].get(group), dict)
            or gate_id not in scenario["structure"][group]):
        raise ValueError("Gate must reference existing structural content")
    gate_def = scenario["structure"][group][gate_id]
    reqs = gate_def.get("requires") if isinstance(gate_def, dict) else None
    if (not isinstance(reqs, list) or index >= len(reqs)
            or not isinstance(reqs[index], dict)
            or set(reqs[index]) != {"type", "id", "value"}
            or reqs[index]["type"] != "currency_at_least"):
        raise ValueError("Only existing currency-at-least threshold can be tuned")
    original_threshold = amount(reqs[index]["value"])
    factors, targets = [amount(v) for v in multipliers], [amount(v) for v in thresholds]
    if (any(v <= 0 for v in factors + targets)
            or len(set(factors)) != len(factors)
            or len(set(targets)) != len(targets)):
        raise ValueError("Candidate axis values must be positive and unique")
    candidates, combos = [], {}
    for i, j in product(range(len(factors)), range(len(targets))):
        factor, threshold = factors[i], targets[j]
        if factor == 1 and threshold == original_threshold:
            continue
        changes = []
        if factor != 1:
            rate_def = deepcopy(scenario["economy"][rate_group][rate_id])
            if rate_group == "currencies":
                rate_def["rate"] = str(original_rate * factor)
            else:
                rate_def["production"][rate_field] = str(original_rate * factor)
            changes.append({"group": rate_group, "id": rate_id, "definition": rate_def})
        if threshold != original_threshold:
            changed_gate = deepcopy(gate_def)
            changed_gate["requires"][index]["value"] = str(threshold)
            changes.append({"group": group, "id": gate_id, "definition": changed_gate})
        name = "joint_" + str(i+1) + "_" + str(j+1)
        candidates.append({"id": name, "changes": changes})
        combos[name] = (factor, threshold)
    if not candidates:
        raise ValueError("At least one joint candidate must change the baseline")
    run_spec = {**deepcopy(portfolio), "candidates": candidates, "ablate": False}
    report = evaluate_design_portfolio(run_spec)
    rows = []
    for row in [report["baseline"], *report["candidate_results"]]:
        factor, threshold = combos.get(row["id"], (Decimal(1), original_threshold))
        goals = [g for policy in row["policies"].values()
                 for g in policy["goal_observations"]]
        rows.append({
            "id": row["id"], "rate_multiplier": factor,
            "gate_threshold": threshold,
            "qualified": row["qualified"],
            "pareto_front": row["pareto_front"],
            "class": row["class"],
            "total_absolute_timing_error": row["total_absolute_timing_error"],
            "worst_policy_terminal_balance": row["worst_policy_terminal_balance"],
            "observed_goal_count": sum(g["observed"] is not None for g in goals),
            "total_goal_count": len(goals),
            "goal_observations": [{
                "policy": g["policy"], "type": g["type"], "id": g["id"],
                "target": g["target"], "observed": g["observed"],
                "tolerance": g["tolerance"], "qualified": g["qualified"],
                "right_censored": g["right_censored"]}
                for g in goals],
        })
    available = [r for r in rows if r["total_absolute_timing_error"] is not None]
    closest = (min(available, key=lambda r: (r["total_absolute_timing_error"],
                   r["id"] != "baseline", r["id"]))["id"] if available else None)
    return {
        "status": "qualified_joint_candidate" if report["recommended_id"] is not None
                  else "no_qualified_joint_candidate",
        "rate_target": deepcopy(rate_input["target"]),
        "gate_target": deepcopy(gate_target),
        "baseline_rate": original_rate,
        "baseline_gate_threshold": original_threshold,
        "rate_multipliers": factors,
        "gate_thresholds": targets,
        "rows": rows, "recommended_id": report["recommended_id"],
        "closest_fully_observed_id": closest,
        "recommended_scenario": report["recommended_scenario"],
        "original_game_parity_verified": False, "automatic_balance_ready": False,
        "user_approved": False, "applied": False,
        "caveat": (
            "Finite Cartesian product (at most twelve) of user-declared rate "
            "multipliers and existing currency gate thresholds. Both axes are "
            "evaluated together against all declared policies/goals, not "
            "optimized over unknown original mechanics. No inferred human "
            "elapsed time, original full-game parity or applied changes."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    raw=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    result=json.dumps(tune_joint_growth(raw),default=_json_safe,ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(result,encoding="utf-8")
    else:
        print(result,end="")


if __name__=="__main__":
    main()
