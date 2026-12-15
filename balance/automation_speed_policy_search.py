"""Bounded, explicitly sampled speed-purchase timing comparison.

This is a *policy choice* search; no source-game purchase timestamps inferred.
Only user-proposed representative times are enumerated.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from .model import amount
from .structural_scenario_cli import evaluate_structural_scenario, _json_safe

MAX_CHOICES = 12
MAX_TOTAL_EVALUATIONS = 300000
SUPPORTED_EVENTS = {
    "automatic_action", "automation_speed_upgrade", "automation_activation",
    "automation_granted", "automation_purchase", "layer_unlock",
    "layer_purchase", "milestone", "automatic_reset", "scheduled_reset",
}


def compare_speed_purchase_times(spec):
    if (not isinstance(spec, dict) or
            set(spec) != {"scenario", "automation_id", "purchase_times",
                          "goal", "terminal_currency"}):
        raise ValueError("Specify scenario/automation_id/purchase_times/goal/terminal_currency")
    scenario, ident, times = spec["scenario"], spec["automation_id"], spec["purchase_times"]
    if (not isinstance(scenario, dict) or not isinstance(ident, str) or not ident
            or not isinstance(times, list) or not 1 <= len(times) <= MAX_CHOICES):
        raise ValueError("Invalid speed policy search")
    auto = scenario.get("structure", {}).get("automations", {}).get(ident)
    if not isinstance(auto, dict) or "speed_upgrade" not in auto:
        raise ValueError("Speed policy requires an existing speed-upgrade automation")
    if "speed_upgrade_schedule" in scenario:
        raise ValueError("Do not combine fixed speed schedule and timing search")
    if "duration" not in scenario or "step" not in scenario:
        raise ValueError("Scenario needs duration and step")
    duration, step = amount(scenario["duration"]), amount(scenario["step"])
    if not step or duration % step:
        raise ValueError("Scenario duration must be tick aligned")
    ticks = int(duration // step)
    if ticks > 100000000 or len(times) * (ticks + 1) > MAX_TOTAL_EVALUATIONS and not scenario.get("accelerated"):
        raise ValueError("Speed search fixed tick resource limit exceeded")
    currency = spec["terminal_currency"]
    if currency not in scenario.get("economy", {}).get("currencies", {}):
        raise ValueError("Unknown terminal currency")
    goal = spec["goal"]
    if (not isinstance(goal, dict) or
            set(goal) != {"type", "id", "occurrence", "target", "tolerance"} or
            goal["type"] not in SUPPORTED_EVENTS or
            not isinstance(goal["id"], str) or not goal["id"] or
            type(goal["occurrence"]) is not int or not 1 <= goal["occurrence"] <= 10000):
        raise ValueError("Unsupported timing goal")
    target, tolerance = amount(goal["target"]), amount(goal["tolerance"])
    parsed, identifiers = [], set()
    for candidate in times:
        t = None if candidate is None else amount(candidate)
        if t is not None and (t > duration or t % step):
            raise ValueError("Speed schedule candidate off tick or out of horizon")
        if t in identifiers:
            raise ValueError("Duplicate speed purchase candidate")
        identifiers.add(t)
        parsed.append(t)
    eval_cap = min(100000, ticks + 1)
    if len(times) * eval_cap > MAX_TOTAL_EVALUATIONS:
        raise ValueError("Speed schedule evaluation budget exceeded")
    rows = []
    for t in parsed:
        run = deepcopy(scenario)
        run["speed_upgrade_schedule"] = [] if t is None else [{"time": str(t), "id": ident}]
        run["max_ticks"] = max(ticks, 1)
        run["max_evaluations"] = eval_cap
        report = evaluate_structural_scenario(run)
        matches = [e["time"] for e in report["event_timeline"]
                   if e["type"] == goal["type"] and e["id"] == goal["id"]]
        observed = matches[goal["occurrence"] - 1] if len(matches) >= goal["occurrence"] else None
        error = abs(observed - target) if observed is not None else None
        successful = report["automation_speed_purchases"].get(ident, 0) if "automation_speed_purchases" in report else 0
        rows.append({
            "purchase_time": t, "purchase_executed": successful > 0,
            "goal_observed": observed, "goal_error": error,
            "goal_qualified": error is not None and error <= tolerance,
            "terminal_balance": report["final_state"]["balances"][currency],
            "action_levels": report["final_state"]["action_levels"],
            "automation_speed_levels": report.get("automation_speed_levels"),
            "automatic_actions_executed": report["automatic_actions_executed"],
            "tick_evaluations": report["tick_evaluations"],
        })
    valid = [row for row in rows if row["goal_qualified"]]
    for row in rows:
        row["pareto_front"] = row in valid and not any(
            other is not row and
            other["goal_error"] <= row["goal_error"] and
            other["terminal_balance"] >= row["terminal_balance"] and
            (other["goal_error"] < row["goal_error"] or
             other["terminal_balance"] > row["terminal_balance"])
            for other in valid)
    frontier = sorted((row for row in valid if row["pareto_front"]),
                      key=lambda row: (row["goal_error"], -row["terminal_balance"],
                                       row["purchase_time"] is not None,
                                       row["purchase_time"] or Decimal(0)))
    return {
        "status": "bounded_hypothetical_speed_policy_search",
        "goal": {**goal, "target": target, "tolerance": tolerance},
        "candidate_results": rows,
        "recommended_purchase_time": frontier[0]["purchase_time"] if frontier else None,
        "has_qualified_choice": bool(frontier),
        "frontier_purchase_times": [row["purchase_time"] for row in frontier],
        "ambiguous_none_choice": bool(frontier and frontier[0]["purchase_time"] is None),
        "evaluated_choices": len(rows),
        "automatic_balance_ready": False, "original_game_parity_verified": False,
        "caveat": "Only finitely declared representative purchase times; does not "
                  "search arbitrary actions, recommend source-game timings or "
                  "infer human input seconds. A null recommendation may mean "
                  "no qualifying choice: inspect has_qualified_choice.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    out = json.dumps(compare_speed_purchase_times(spec), default=_json_safe,
                     ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(out, encoding="utf-8")
    else:
        print(out, end="")


if __name__ == "__main__":
    main()
