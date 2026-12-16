"""Bounded goal-driven rate tuning using the existing synthetic design portfolio.

Only user-declared multiplier values and one explicitly named existing rate
are varied. This is not source-game mining, global optimization, or approval.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from .model import amount
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


_ALLOWED_PORTFOLIO = {"scenario", "policies", "goals", "terminal_currency",
                      "accelerated", "max_evaluations_per_run"}
_TARGETS = {"currency_rate", "action_production"}
_MAX_MULTIPLIERS = 12


def _rate_target(economy, target):
    if not isinstance(target, dict) or target.get("kind") not in _TARGETS:
        raise ValueError("Tuning target must be a supported rate kind")
    kind, ident = target["kind"], target.get("id")
    if not isinstance(ident, str) or not ident:
        raise ValueError("Rate target must name an existing definition")
    if kind == "currency_rate":
        if set(target) != {"kind", "id"}:
            raise ValueError("Currency rate target requires exact kind and id")
        entries = economy.get("currencies", {})
        if ident not in entries:
            raise ValueError("Unknown currency rate target")
        return entries[ident], "rate", "currencies", ident
    if set(target) != {"kind", "id", "currency"}:
        raise ValueError("Action production target requires action and currency")
    actions = economy.get("actions", {})
    currency = target["currency"]
    if ident not in actions or currency not in actions[ident].get("production", {}):
        raise ValueError("Unknown existing action production rate")
    return actions[ident]["production"], currency, "actions", ident


def tune_goal_rates(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio", "tuning"}:
        raise ValueError("Expected exact portfolio and tuning settings")
    raw, tune = spec["portfolio"], spec["tuning"]
    if (not isinstance(raw, dict) or not {"scenario", "policies", "goals",
            "terminal_currency"} <= set(raw) or set(raw) - _ALLOWED_PORTFOLIO):
        raise ValueError("Expected portfolio without predeclared candidates")
    if (not isinstance(tune, dict)
            or set(tune) != {"target", "multipliers"}
            or not isinstance(tune["multipliers"], list)
            or not 1 <= len(tune["multipliers"]) <= _MAX_MULTIPLIERS):
        raise ValueError("Tuning requires a bounded multiplier list")
    scenario = raw["scenario"]
    if not isinstance(scenario, dict) or not isinstance(scenario.get("economy"), dict):
        raise ValueError("Missing scenario economy")
    definition, field, group, ident = _rate_target(scenario["economy"], tune["target"])
    original = amount(definition.get(field, "0"))
    if original <= 0:
        raise ValueError("Multiplicative tuning needs a positive base rate")
    multipliers, seen = [], set()
    for value in tune["multipliers"]:
        multiplier = amount(value)
        if multiplier <= 0 or multiplier in seen:
            raise ValueError("Multipliers must be positive and unique")
        seen.add(multiplier)
        multipliers.append(multiplier)
    candidates, metadata = [], {}
    for i, multiplier in enumerate(multipliers, start=1):
        if multiplier == 1:
            continue  # The baseline is always evaluated by the portfolio.
        new_rate = original * multiplier
        adjusted = deepcopy(scenario["economy"][group][ident])
        if group == "currencies":
            adjusted["rate"] = str(new_rate)
        else:
            adjusted["production"][field] = str(new_rate)
        key = "rate_variant_" + str(i)
        candidates.append({"id": key, "changes": [{
            "group": group, "id": ident, "definition": adjusted}]})
        metadata[key] = {"multiplier": multiplier, "rate": new_rate}
    if not candidates:
        raise ValueError("At least one multiplier must differ from baseline")
    portfolio = {**deepcopy(raw), "candidates": candidates, "ablate": False}
    report = evaluate_design_portfolio(portfolio)
    rows = []
    for row in [report["baseline"], *report["candidate_results"]]:
        missing_goals = []
        for policy_id, policy in row["policies"].items():
            for goal in policy["goal_observations"]:
                if goal["observed"] is None:
                    missing_goals.append({
                        "policy": policy_id, "event_type": goal["type"],
                        "id": goal["id"], "occurrence": goal["occurrence"],
                        "right_censored": goal["right_censored"],
                        "content_absent": goal["content_absent"]})
        rows.append({
            "id": row["id"],
            "multiplier": metadata[row["id"]]["multiplier"] if row["id"] != "baseline" else Decimal(1),
            "rate": metadata[row["id"]]["rate"] if row["id"] != "baseline" else original,
            "qualified": row["qualified"], "pareto_front": row["pareto_front"],
            "total_absolute_timing_error": row["total_absolute_timing_error"],
            "worst_policy_terminal_balance": row["worst_policy_terminal_balance"],
            "missing_goals": missing_goals,
            "policy_outcomes": {
                name: {"status": policy["status"],
                       "goal_observations": policy["goal_observations"]}
                for name, policy in row["policies"].items()},
        })
    fully_observed = [x for x in rows if x["total_absolute_timing_error"] is not None]
    closest = (min(fully_observed, key=lambda x: (
        x["total_absolute_timing_error"],
        x["id"] != "baseline", x["id"]))["id"] if fully_observed else None)
    return {
        "status": "qualified_candidate_found" if report["recommended_id"] is not None
                  else "no_qualified_tuning",
        "target": deepcopy(tune["target"]),
        "baseline_rate": original,
        "requested_multipliers": multipliers,
        "evaluated_variants_including_baseline": len(rows),
        "rows": rows,
        "recommended_id": report["recommended_id"],
        "closest_fully_observed_id": closest,
        "recommended_scenario": report["recommended_scenario"],
        "original_game_parity_verified": False,
        "automatic_balance_ready": False,
        "user_approved": False,
        "applied": False,
        "caveat": (
            "Finite user-specified multiplicative changes to one existing "
            "rate only; policy inputs and structural content remain declared. "
            "A closest observed candidate is NOT qualified if any goal misses "
            "its tolerance. Unobserved events remain missing, not zero. "
            "No cross-game clock conversion, real-player timing or approval."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    output = json.dumps(tune_goal_rates(spec), default=_json_safe, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
