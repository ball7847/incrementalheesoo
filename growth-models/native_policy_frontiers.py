"""Compare *observed* fresh-source policy outcomes within each game only.

No new original runtime is executed here. Missing unlock times are censored, not infinity.
Neither a global optimizer nor an automatic balance-ready dataset.
"""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "imr": ROOT / "games/imr/rank-muscler-dom-100s-summary.json",
    "dd": ROOT / "games/dd/fresh-miner-dragon-600s-summary.json",
}
OUTPUT = ROOT / "growth-models/native-policy-frontiers.json"


def numeric(value):
    if isinstance(value, bool) or value is None:
        raise ValueError("missing/non-numeric objective")
    x = float(value)
    if not math.isfinite(x) or x < 0:
        raise ValueError("nonfinite/negative objective")
    return x


def policy_rows(game, source):
    assert source["game_id"] == game
    assert source["model_level"] == "M2"
    assert source["automatic_balance_ready"] is False
    rows = []
    for item in source["policies"]:
        f = item["final"]
        if game == "imr":
            # Both objectives maximize: currency on hand AND terminal production.
            values = {"terminal_currency": numeric(f["mass"]),
                      "terminal_production": numeric(f["massPerSecond"])}
            actions = {"rank_bought_at": item["rankBoughtAt"],
                       "first_muscler_at": item["firstMusclerAt"]}
        else:
            # One objective minimizes first Dragon time; one maximizes final Gold.
            # A missing firstDragon is *censored*, never treated as +infinity.
            values = {"first_dragon_seconds": None if item["firstDragon"] is None
                      else numeric(item["firstDragon"]),
                      "terminal_currency": numeric(f["gold"])}
            actions = item["calls"]
        rows.append({"policy_id": item["policy"], "objectives": values,
                     "action_observations": actions})
    assert len({p["policy_id"] for p in rows}) == len(rows)
    return rows


def dominates(a, b, directions):
    av, bv = a["objectives"], b["objectives"]
    if any(av[k] is None or bv[k] is None for k in directions):
        return False
    at_least = all(av[k] >= bv[k] if direction == "max" else av[k] <= bv[k]
                   for k, direction in directions.items())
    strict = any(av[k] > bv[k] if direction == "max" else av[k] < bv[k]
                 for k, direction in directions.items())
    return at_least and strict


def build(imr, dd):
    games = []
    for game, source, directions, horizon in (
        ("imr", imr, {"terminal_currency": "max", "terminal_production": "max"}, 100),
        ("dd", dd, {"first_dragon_seconds": "min", "terminal_currency": "max"}, 600),
    ):
        if game == "imr":
            assert source["source_files_sha256_checked"] == 46
            assert source["policy_snapshot_count"] == 600
            assert len(source["policies"]) == 6
        else:
            assert source["original_git_files_checked"] == 22
            assert source["policy_checkpoint_count"] == 3000
            assert len(source["policies"]) == 5
            assert source["time_basis"] == "synthetic_game_seconds"
        rows = policy_rows(game, source)
        for p in rows:
            complete = all(v is not None for v in p["objectives"].values())
            p["complete_objectives"] = complete
            p["dominated_by"] = ([q["policy_id"] for q in rows
                                  if q["policy_id"] != p["policy_id"] and dominates(q, p, directions)]
                                 if complete else [])
            p["frontier_status"] = ("unassessable_censored_goal" if not complete
                                   else "dominated_observed" if p["dominated_by"]
                                   else "nondominated_observed")
        games.append({"game_id": game, "source_path": str(SOURCES[game].relative_to(ROOT)),
                      "version_id": source.get("version_id", source.get("source_commit")),
                      "model_level": "M2", "horizon_game_seconds": horizon,
                      "objective_directions": directions, "policies": rows})
    return {
        "schema_version": 1,
        "analysis": "within-game observed Pareto frontiers; no cross-game currency comparison",
        "normal_human_play_verified": False,
        "automatic_balance_ready": False,
        "independent_reference_crosscheck": False,
        "limitations": [
            "Derived only from two previously executed original Chromium M2 policy experiments.",
            "Only terminal currency and production (IMR) or Dragon time and Gold (DD) are compared.",
            "DD missing Dragon times are right-censored within 600 synthetic seconds, not infinity.",
            "Policies have different action budgets and investment paths; objective dominance does not mean overall gameplay preference.",
            "IMR 100s and DD 600s are different games, resource scales and input regimes.",
            "DD GitHub source has two recorded deployed-file SHA conflicts.",
            "Not evidence of human time, global optimality, save/offline behavior or automatic balance readiness.",
        ],
        "games": games,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    payload = build(*(json.loads(SOURCES[g].read_text(encoding="utf-8")) for g in ("imr", "dd")))
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if json.loads(OUTPUT.read_text(encoding="utf-8")) != payload:
            raise SystemExit("native policy frontiers output is stale")
    else:
        OUTPUT.write_text(serialized, encoding="utf-8")
    print({g["game_id"]: {p["policy_id"]: p["frontier_status"] for p in g["policies"]}
           for g in payload["games"]})


if __name__ == "__main__":
    main()
