"""One bounded, read-only growth-design brief across rate, gate and joint edits.

This is a deterministic *synthetic* design decision pipeline. It compares a
single common pool of user-declared candidates under the exact same policies,
goals and budget. Source-game rules and human elapsed times are not inferred.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from .model import amount, integer
from .goal_guided_rate_tuning import _rate_target
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe

PORTFOLIO_FIELDS = {
    "scenario", "policies", "goals", "terminal_currency",
    "accelerated", "max_evaluations_per_run",
}
GROUPS = {"milestones", "layers", "automations", "resets"}
MAX_CANDIDATES = 12


def _read_rate(scenario, spec):
    if not isinstance(spec, dict) or set(spec) != {"target", "multipliers"}:
        raise ValueError("Rate axis requires target and multipliers")
    multipliers = spec["multipliers"]
    if not isinstance(multipliers, list) or not 1 <= len(multipliers) <= MAX_CANDIDATES:
        raise ValueError("Rate multipliers must be a bounded list")
    values = [amount(value) for value in multipliers]
    if any(v <= 0 for v in values) or len(values) != len(set(values)):
        raise ValueError("Rate multipliers must be positive and distinct")
    obj, field, group, ident = _rate_target(scenario["economy"], spec["target"])
    base = amount(obj.get(field, 0))
    if base <= 0:
        raise ValueError("Rate baseline must be positive")
    return {"values": values, "base": base, "group": group, "id": ident,
            "field": field, "target": deepcopy(spec["target"])}


def _read_gate(scenario, spec):
    if not isinstance(spec, dict) or set(spec) != {"target", "thresholds"}:
        raise ValueError("Gate axis requires target and thresholds")
    choices = spec["thresholds"]
    if not isinstance(choices, list) or not 1 <= len(choices) <= MAX_CANDIDATES:
        raise ValueError("Gate thresholds must be a bounded list")
    values = [amount(value) for value in choices]
    if any(v <= 0 for v in values) or len(values) != len(set(values)):
        raise ValueError("Gate thresholds must be positive and distinct")
    target = spec["target"]
    if not isinstance(target, dict) or set(target) != {"group", "id", "condition_index"}:
        raise ValueError("Gate requires exact group, id and condition index")
    group, ident, index = target["group"], target["id"], integer(target["condition_index"], 0)
    if group not in GROUPS or not isinstance(ident, str) or not ident:
        raise ValueError("Unknown structural gate")
    definition = scenario["structure"].get(group, {}).get(ident)
    if not isinstance(definition, dict) or not isinstance(definition.get("requires"), list):
        raise ValueError("Gate must name an existing definition with prerequisites")
    rules = definition["requires"]
    if index >= len(rules) or not isinstance(rules[index], dict) or (
            set(rules[index]) != {"type", "id", "value"}
            or rules[index]["type"] != "currency_at_least"):
        raise ValueError("Only an existing currency_at_least predicate can be tuned")
    return {"values": values, "base": amount(rules[index]["value"]),
            "group": group, "id": ident, "index": index,
            "target": deepcopy(target)}


def _change_rate(scenario, rate, factor):
    definition = deepcopy(scenario["economy"][rate["group"]][rate["id"]])
    if rate["group"] == "currencies":
        definition["rate"] = str(rate["base"] * factor)
    else:
        definition["production"][rate["field"]] = str(rate["base"] * factor)
    return {"group": rate["group"], "id": rate["id"], "definition": definition}


def _change_gate(scenario, gate, threshold):
    definition = deepcopy(scenario["structure"][gate["group"]][gate["id"]])
    definition["requires"][gate["index"]]["value"] = str(threshold)
    return {"group": gate["group"], "id": gate["id"], "definition": definition}


def _observations(row):
    goals = []
    for name, policy in row["policies"].items():
        for goal in policy["goal_observations"]:
            if policy["status"] != "executed":
                outcome = "run_ineligible"
            elif goal["content_absent"]:
                outcome = "content_absent"
            elif goal["observed"] is None:
                outcome = "right_censored" if goal["right_censored"] else "unobserved"
            elif goal["qualified"]:
                outcome = "within_target"
            elif goal["observed"] < goal["target"] - goal["tolerance"]:
                outcome = "too_early"
            else:
                outcome = "too_late"
            goals.append({
                "policy": name, "type": goal["type"], "id": goal["id"],
                "occurrence": goal["occurrence"], "target": goal["target"],
                "tolerance": goal["tolerance"], "observed": goal["observed"],
                "outcome": outcome, "qualified": goal["qualified"],
            })
    return goals


def review_growth_brief(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio", "tuning"}:
        raise ValueError("Expected exact portfolio and tuning")
    raw, tune = spec["portfolio"], spec["tuning"]
    if (not isinstance(raw, dict)
            or not {"scenario", "policies", "goals", "terminal_currency"} <= set(raw)
            or set(raw) - PORTFOLIO_FIELDS):
        raise ValueError("Portfolio requires scenarios and explicit goals without candidate edits")
    if (not isinstance(tune, dict) or not tune
            or set(tune) - {"rate", "gate", "include_joint"}
            or ("rate" not in tune and "gate" not in tune)
            or type(tune.get("include_joint", False)) is not bool):
        raise ValueError("Tuning needs declared rate or gate and optional joint toggle")
    scenario = raw["scenario"]
    if (not isinstance(scenario, dict)
            or not isinstance(scenario.get("economy"), dict)
            or not isinstance(scenario.get("structure"), dict)):
        raise ValueError("Missing economy or structure")
    rate = _read_rate(scenario, tune["rate"]) if "rate" in tune else None
    gate = _read_gate(scenario, tune["gate"]) if "gate" in tune else None
    joint = tune.get("include_joint", False)
    if joint and (rate is None or gate is None):
        raise ValueError("Joint tuning requires both declared axes")
    candidates, labels = [], {}
    if rate:
        for i, factor in enumerate(rate["values"], 1):
            if factor == 1:
                continue
            ident = f"rate_{i}"
            candidates.append({"id": ident, "changes": [_change_rate(scenario, rate, factor)]})
            labels[ident] = {"strategy": "rate_only", "rate_multiplier": factor,
                             "gate_threshold": gate["base"] if gate else None}
    if gate:
        for j, threshold in enumerate(gate["values"], 1):
            if threshold == gate["base"]:
                continue
            ident = f"gate_{j}"
            candidates.append({"id": ident, "changes": [_change_gate(scenario, gate, threshold)]})
            labels[ident] = {"strategy": "gate_only",
                             "rate_multiplier": Decimal(1) if rate else None,
                             "gate_threshold": threshold}
    if joint:
        for i, factor in enumerate(rate["values"], 1):
            if factor == 1:
                continue
            for j, threshold in enumerate(gate["values"], 1):
                if threshold == gate["base"]:
                    continue
                ident = f"joint_{i}_{j}"
                candidates.append({"id": ident, "changes": [
                    _change_rate(scenario, rate, factor),
                    _change_gate(scenario, gate, threshold)]})
                labels[ident] = {"strategy": "joint",
                                 "rate_multiplier": factor,
                                 "gate_threshold": threshold}
    if not candidates or len(candidates) > MAX_CANDIDATES:
        raise ValueError("Select one to twelve non-baseline design candidates")
    report = evaluate_design_portfolio({
        **deepcopy(raw), "candidates": candidates, "ablate": False})
    baseline = {"strategy": "baseline",
                "rate_multiplier": Decimal(1) if rate else None,
                "gate_threshold": gate["base"] if gate else None}
    labels["baseline"] = baseline
    rows = []
    for row in [report["baseline"], *report["candidate_results"]]:
        observations = _observations(row)
        record = {
            "id": row["id"], **labels[row["id"]],
            "qualified": row["qualified"], "pareto_front": row["pareto_front"],
            "total_absolute_timing_error": row["total_absolute_timing_error"],
            "worst_policy_terminal_balance": row["worst_policy_terminal_balance"],
            "goals": observations, "all_goals_observed": all(
                x["observed"] is not None for x in observations),
            "policy_statuses": {k: v["status"] for k, v in row["policies"].items()},
            "changed_definition_count": len(row["changes"]),
        }
        rows.append(record)
    qualified = [row for row in rows if row["qualified"]]
    # The established Pareto winner remains the selected candidate. A simple
    # alternative is shown separately, never substituted without disclosure.
    least_edit_qualified = (min(qualified, key=lambda x: (
        x["changed_definition_count"], x["total_absolute_timing_error"],
        -x["worst_policy_terminal_balance"], x["id"]))["id"]
        if qualified else None)
    observed = [row for row in rows if row["total_absolute_timing_error"] is not None]
    closest = (min(observed, key=lambda x: (
        x["total_absolute_timing_error"], x["changed_definition_count"],
        x["id"]))["id"] if observed else None)
    return {
        "status": "qualified_design_proposal" if report["recommended_id"] is not None
                  else "no_qualified_design_proposal",
        "candidate_count_including_baseline": len(rows),
        "comparison_scope": "one_common_synthetic_portfolio",
        "rate_target": rate["target"] if rate else None,
        "gate_target": gate["target"] if gate else None,
        "joint_candidates_included": joint,
        "rows": rows,
        "recommended_id": report["recommended_id"],
        "least_edited_qualified_id": least_edit_qualified,
        "closest_fully_observed_id": closest,
        "recommended_scenario": report["recommended_scenario"],
        "original_game_parity_verified": False,
        "real_world_timing_verified": False,
        "automatic_balance_ready": False,
        "user_approved": False, "applied": False,
        "caveat": (
            "All options are tested in a single bounded portfolio against "
            "identical declared policies and synthetic game-second goals. "
            "A closest observed but unqualified design is not a recommendation. "
            "No inferred source mechanics, exact human elapsed time, global "
            "optimality, original-game parity or application is claimed."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    data = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    output = json.dumps(review_growth_brief(data), default=_json_safe,
                        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
