"""Query only recorded M2 original-browser policy outcomes, without extrapolation.

Examples:
 python growth-models/native_goal_query.py --game dd --constraint 'first_dragon_seconds<=150' --constraint 'terminal_currency>=2000'
 python growth-models/native_goal_query.py --game imr --constraint 'terminal_currency>=300' --constraint 'terminal_production>=5'

Requires same-game snapshots. Censored targets remain UNKNOWN, not infeasible.
"""
import argparse
import json
import math
import operator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "growth-models" / "native-policy-frontiers.json"

OPERATORS = {"<=": operator.le, ">=": operator.ge}
ALLOWED = {
    "dd": {"first_dragon_seconds": "<=", "terminal_currency": ">="},
    "imr": {"terminal_currency": ">=", "terminal_production": ">="},
}


def parse_constraint(raw, game):
    if game not in ALLOWED:
        raise ValueError("unsupported game")
    for symbol in ("<=", ">="):
        if symbol in raw:
            key, number = raw.split(symbol, 1)
            if key not in ALLOWED[game] or ALLOWED[game][key] != symbol:
                raise ValueError("unsupported goal or wrong objective direction")
            try:
                threshold = float(number)
            except ValueError:
                raise ValueError("constraint must use a numeric threshold") from None
            if not math.isfinite(threshold) or threshold < 0:
                raise ValueError("threshold must be finite and nonnegative")
            return key, symbol, threshold
    raise ValueError("constraint format must be goal<=number or goal>=number")


def select(snapshot, game, constraints):
    if game not in ALLOWED:
        raise ValueError("unknown game")
    if not constraints:
        raise ValueError("at least one constraint is required")
    matches = [g for g in snapshot["games"] if g["game_id"] == game]
    if len(matches) != 1:
        raise ValueError("game source absent or duplicated")
    cohort = matches[0]
    if snapshot["automatic_balance_ready"] is not False or snapshot["normal_human_play_verified"] is not False:
        raise ValueError("source eligibility unexpectedly modified")
    if cohort["model_level"] != "M2":
        raise ValueError("query is restricted to current M2 source observations")
    parsed = [parse_constraint(c, game) for c in constraints]
    if len({p[0] for p in parsed}) != len(parsed):
        raise ValueError("duplicate objective condition")
    outcomes = []
    for policy in cohort["policies"]:
        reasons = []
        unresolved = []
        for key, cmp_symbol, threshold in parsed:
            observed = policy["objectives"][key]
            if observed is None:
                unresolved.append(key + ":not_observed_within_horizon")
            elif (isinstance(observed, bool) or not isinstance(observed, (int, float))
                  or not math.isfinite(observed)):
                raise ValueError("nonfinite or malformed observed objective")
            elif not OPERATORS[cmp_symbol](observed, threshold):
                reasons.append(key + ":observed_outside_constraint")
        status = ("observed_outside" if reasons else
                  "unknown_censored" if unresolved else "meets_observed_constraints")
        outcomes.append({
            "policy_id": policy["policy_id"], "status": status,
            "objectives": {k: policy["objectives"][k] for k, _, _ in parsed},
            "reasons": reasons + unresolved,
            "frontier_status": policy["frontier_status"],
        })
    feasible = [p["policy_id"] for p in outcomes if p["status"] == "meets_observed_constraints"]
    return {
        "game_id": game,
        "version_id": cohort["version_id"],
        "source_path": cohort["source_path"],
        "horizon_game_seconds": cohort["horizon_game_seconds"],
        "model_level": "M2",
        "normal_human_play_verified": False, "automatic_balance_ready": False,
        "constraints": [{"objective": k, "operator": symbol, "threshold": threshold}
                        for k, symbol, threshold in parsed],
        "matching_observed_policy_ids": feasible,
        "outcomes": outcomes,
        "interpretation": "Fixed original-browser policies only; no extrapolation or optimality claim.",
        "missing_goal_policy": "unknown_censored; not silently infeasible or infinite",
        "action_budget": "not matched across policies; query does not optimize input cost",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", choices=sorted(ALLOWED), required=True)
    parser.add_argument("--constraint", action="append", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        snapshot = json.loads(INPUT.read_text(encoding="utf-8"))
        output = select(snapshot, args.game, args.constraint)
    except (ValueError, KeyError, TypeError) as e:
        parser.error(str(e))
    data = json.dumps(output, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
