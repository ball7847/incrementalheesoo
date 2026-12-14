"""Rebuild strictly within-game DD 3600s policy Pareto frontiers from original Chromium observations.

All seven runs use the same pinned official Git SHA and 3600 synthetic source
seconds, but have different Miner purchase costs/action budgets. Derivation
is not a new game run, global strategy search or automatic-balance approval.
"""
import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "one_and_bulk": ROOT / "games/dd/fresh-miner-comparison-3600s-summary.json",
    "reinvest": ROOT / "games/dd/fresh-miner-reinvest-3600s-summary.json",
    "stop1200": ROOT / "games/dd/fresh-stop-reinvest-3600s-summary.json",
    "sweep": ROOT / "games/dd/fresh-cutoff-sweep-3600s-summary.json",
}
OUT = ROOT / "growth-models/dd-native-seven-policy-3600s-frontier.json"
PIN = "0ed545495bc779077a41832b24b164e6d85eeaa1"
IDS = ["miner-one", "miner-buy-max", "miner-reinvest",
       "cutoff600", "cutoff1200", "cutoff1800", "cutoff2400"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def num(x):
    require(isinstance(x, (int, str)) and not isinstance(x, bool), "invalid source numeric type")
    try:
        v = Decimal(x)
    except InvalidOperation as exc:
        raise ValueError("invalid source decimal") from exc
    require(v.is_finite() and v >= 0, "negative or nonfinite source numeric")
    return v


def dominates(a, b, goals):
    strict = False
    for name, direction in goals.items():
        left, right = num(a["objectives"][name]), num(b["objectives"][name])
        if direction == "max":
            if left < right:
                return False
            strict |= left > right
        elif direction == "min":
            if left > right:
                return False
            strict |= left < right
        else:
            raise ValueError("unknown goal direction")
    return strict


def build(sources):
    for key, src in sources.items():
        require(src["game_id"] == "dd" and src["source_commit"] == PIN,
                "source commit or game drift: " + key)
        require(src["horizon_seconds"] == 3600 and src["time_basis"] == "synthetic_game_seconds",
                "time basis or horizon drift: " + key)
        require(src["model_level"] == "M2" and src["automatic_balance_ready"] is False
                and src["normal_human_play_verified"] is False,
                "source evidence level upgraded without verification: " + key)
        require(src["matching_deployed_sha256"] == 20,
                "DD source versus deployed mismatch hidden")
        require(src.get("recorded_deployment_conflicts", src.get("source_deployment_conflicts")) == 2,
                "DD two source/deployed conflicts hidden")
        check_count = (src.get("source_git_files_checked")
                       or src.get("source_files_checked") or src.get("source_sha256_files_checked"))
        require(check_count == 22, "DD original source hash count changed")
        require(src["source_ci_run"] > 0, "missing source-browser CI provenance")
    by_id = {
        **{p["policy"]: (p, "one_and_bulk") for p in sources["one_and_bulk"]["policies"]},
        "miner-reinvest": (sources["reinvest"], "reinvest"),
        "cutoff1200": (sources["stop1200"], "stop1200"),
        **{p["policy"]: (p, "sweep") for p in sources["sweep"]["policies"]},
    }
    require(set(by_id) == set(IDS), "source cohort of seven policies changed")
    rows = []
    for name in IDS:
        original, group = by_id[name]
        final, calls = original["final"], original["calls"]
        require(final["seconds"] == 3600, "terminal observation lost")
        require(calls["click"] == 3600 and calls["dragon"] == 1,
                "different Gold click or Dragon action budget")
        require(original["firstDragon"] is not None
                and 0 <= original["firstDragon"] <= 3600,
                "missing goal event at source horizon")
        require(final["unlocks"] >= 1, "source Dragon event not applied")
        require(num(final["miners"]) >= 0, "negative Miner source state")
        for field in ("gold", "goldPerSecond", "fire", "minerCost"):
            num(final[field])
        rows.append({
            "policy_id": name,
            "source_key": group,
            "objectives": {
                "gold_balance_at_3600": final["gold"],
                "gold_per_second_at_3600": final["goldPerSecond"],
                "first_dragon_seconds": original["firstDragon"],
            },
            "terminal_miners": final["miners"],
            "terminal_fire": final["fire"],
            "clicks": calls["click"],
            "miner_single_purchases": calls["minerSingle"],
            "miner_bulk_successes": calls["minerBulk"],
            "dragon_unlock_purchases": calls["dragon"],
            "miner_bulk_attempts": calls.get("minerBulkAttempts"),
            "miner_bulk_noop_calls": calls.get("minerBulkNoops"),
        })
    objectives = {
        "wealth_vs_rate": {"gold_balance_at_3600": "max", "gold_per_second_at_3600": "max"},
        "dragon_wealth_rate": {
            "first_dragon_seconds": "min",
            "gold_balance_at_3600": "max",
            "gold_per_second_at_3600": "max",
        },
    }
    for row in rows:
        row["frontiers"] = {}
        for name, goals in objectives.items():
            dominators = [p["policy_id"] for p in rows
                          if p["policy_id"] != row["policy_id"] and dominates(p, row, goals)]
            row["frontiers"][name] = {
                "status": "dominated_observed" if dominators else "nondominated_observed",
                "dominated_by": dominators,
            }
    return {
        "schema_version": 1,
        "source_game": "dd",
        "source_commit": PIN,
        "source_paths": {k: str(v.relative_to(ROOT)) for k, v in FILES.items()},
        "source_ci_runs": {k: sources[k]["source_ci_run"] for k in FILES},
        "horizon_game_seconds": 3600,
        "time_basis": "synthetic_game_seconds",
        "source_git_files_sha256_checked": 22,
        "source_matches_deployed": 20,
        "recorded_source_deployment_conflicts": 2,
        "policy_count": len(rows),
        "new_original_runtime_executed": False,
        "model_level": "M2",
        "automatic_balance_ready": False,
        "normal_human_play_verified": False,
        "objective_sets": objectives,
        "policies": rows,
        "limitations": [
            "Original Chromium source observations are pinned to a Git SHA; two public deployed files differ.",
            "Same initial game, 3600 synthetic seconds and Gold click budget; Miner purchase budgets vary.",
            "Dominance is calculated only within seven observed strategies and only selected objectives.",
            "Higher wallet Gold is not cumulative gross Gold earned; earlier Miner spending can make balances fluctuate.",
            "Human time, UI accessibility, other investments, save/offline, Alchemy and global optimality unverified.",
            "No new E4/M3 certification or automatic balance approval.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = build({key: json.loads(path.read_text(encoding="utf8"))
                    for key, path in FILES.items()})
    if args.check:
        require(json.loads(OUT.read_text(encoding="utf8")) == result,
                "DD native 3600s frontier source regeneration changed")
    else:
        OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    print({k: [p["policy_id"] for p in result["policies"]
               if p["frontiers"][k]["status"] == "nondominated_observed"]
           for k in result["objective_sets"]})


if __name__ == "__main__":
    main()
