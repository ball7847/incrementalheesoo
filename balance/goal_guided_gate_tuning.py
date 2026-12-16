"""User-bounded structural gate threshold search against explicit synthetic goals.

Only an EXISTING currency_at_least prerequisite in one existing
milestone/layer/automation/reset is changed. No new original-game rules
are inferred, no human playtime mapping and no approval or mutation.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from .model import amount, integer
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe

GROUPS = {"milestones", "layers", "automations", "resets"}
PORTFOLIO_FIELDS = {"scenario", "policies", "goals", "terminal_currency",
                    "accelerated", "max_evaluations_per_run"}


def tune_goal_gates(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio", "tuning"}:
        raise ValueError("Expected exact portfolio and tuning")
    portfolio, tuning = spec["portfolio"], spec["tuning"]
    if (not isinstance(portfolio, dict)
            or not {"scenario", "policies", "goals", "terminal_currency"} <= set(portfolio)
            or set(portfolio) - PORTFOLIO_FIELDS):
        raise ValueError("Tuning requires a declared portfolio without candidates")
    if (not isinstance(tuning, dict) or set(tuning) != {"gate", "thresholds"}
            or not isinstance(tuning["gate"], dict)
            or not isinstance(tuning["thresholds"], list)
            or not 1 <= len(tuning["thresholds"]) <= 12):
        raise ValueError("Expected a gate and one to twelve thresholds")
    target = tuning["gate"]
    if set(target) != {"group", "id", "condition_index"}:
        raise ValueError("Gate requires group, id and condition_index")
    group, ident = target["group"], target["id"]
    index = integer(target["condition_index"], 0)
    if group not in GROUPS or not isinstance(ident, str) or not ident:
        raise ValueError("Unknown gate group or identifier")
    scenario = portfolio.get("scenario")
    if not isinstance(scenario, dict) or not isinstance(scenario.get("structure"), dict):
        raise ValueError("Missing base structural scenario")
    definitions = scenario["structure"].get(group, {})
    if not isinstance(definitions, dict) or ident not in definitions:
        raise ValueError("Gate must already exist in base scenario")
    definition = definitions[ident]
    if not isinstance(definition, dict) or not isinstance(definition.get("requires"), list):
        raise ValueError("Target gate must have explicit prerequisites")
    conditions = definition["requires"]
    if index >= len(conditions):
        raise ValueError("Missing gate requirement index")
    predicate = conditions[index]
    if (not isinstance(predicate, dict)
            or set(predicate) != {"type", "id", "value"}
            or predicate["type"] != "currency_at_least"):
        raise ValueError("Only existing currency_at_least gate thresholds may be tuned")
    base_value = amount(predicate["value"])
    choices, seen = [], set()
    for raw in tuning["thresholds"]:
        value = amount(raw)
        if value <= 0 or value in seen:
            raise ValueError("Threshold candidates must be positive and unique")
        choices.append(value)
        seen.add(value)
    variants, changes = [], {}
    for i, value in enumerate(choices, 1):
        if value == base_value:
            continue
        ident_candidate = "gate_variant_" + str(i)
        updated = deepcopy(definition)
        updated["requires"][index]["value"] = str(value)
        variants.append({"id": ident_candidate, "changes": [{
            "group": group, "id": ident, "definition": updated}]})
        changes[ident_candidate] = value
    if not variants:
        raise ValueError("No changed threshold candidate was supplied")
    expanded = {**deepcopy(portfolio), "candidates": variants, "ablate": False}
    report = evaluate_design_portfolio(expanded)
    rows = []
    for entry in [report["baseline"], *report["candidate_results"]]:
        missing, observations = [], []
        for policy_name, policy in entry["policies"].items():
            for goal in policy["goal_observations"]:
                observations.append({
                    "policy": policy_name, "event_type": goal["type"],
                    "id": goal["id"], "occurrence": goal["occurrence"],
                    "target": goal["target"], "tolerance": goal["tolerance"],
                    "observed": goal["observed"], "qualified": goal["qualified"],
                    "right_censored": goal["right_censored"],
                    "content_absent": goal["content_absent"]})
                if goal["observed"] is None:
                    missing.append({"policy": policy_name, "event_type": goal["type"],
                                    "id": goal["id"]})
        rows.append({
            "id": entry["id"], "threshold": changes.get(entry["id"], base_value),
            "qualified": entry["qualified"], "pareto_front": entry["pareto_front"],
            "total_absolute_timing_error": entry["total_absolute_timing_error"],
            "worst_policy_terminal_balance": entry["worst_policy_terminal_balance"],
            "goal_observations": observations, "missing_goals": missing,
            "policy_status": {key: val["status"] for key, val in entry["policies"].items()},
        })
    fully_observed = [x for x in rows if x["total_absolute_timing_error"] is not None]
    closest = (min(fully_observed, key=lambda x: (x["total_absolute_timing_error"],
                     x["id"] != "baseline", x["id"]))["id"] if fully_observed else None)
    return {
        "status": "qualified_candidate_found" if report["recommended_id"] is not None
                  else "no_qualified_gate_tuning",
        "target_gate": deepcopy(target),
        "baseline_threshold": base_value,
        "candidate_thresholds": choices,
        "rows": rows, "recommended_id": report["recommended_id"],
        "closest_fully_observed_id": closest,
        "recommended_scenario": report["recommended_scenario"],
        "original_game_parity_verified": False, "automatic_balance_ready": False,
        "user_approved": False, "applied": False,
        "caveat": (
            "Only user-enumerated existing currency gate thresholds are edited. "
            "Compound prerequisites, existing policies and other structure remain "
            "unchanged. A closest fully observed unqualified option is not a "
            "recommendation. No original game equivalence, real-world elapsed "
            "time, or automatic approval is claimed."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    data = json.dumps(tune_goal_gates(spec), ensure_ascii=False,
                      default=_json_safe, indent=2) + "\n"
    if args.output:
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
