"""Evidence-bounded observed source-VM prestige time selector.

Uses only frozen existing source-native experiments. Never simulates new gameplay,
interpolates a censored goal, or ranks different games or starting conditions.
"""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = {
    "shark-first-prestige": {
        "path": "games/shark/prestige-native-sparse-samples.json",
        "game_id": "shark",
        "model_level": "M2",
        "version": "7c4003568bc62e070cb35e612674efce9ee2ef90",
        "horizon": 7200,
    },
    "tpt-second-prestige": {
        "path": "games/tpt/first-p11-two-prestige-samples.json",
        "game_id": "tpt",
        "model_level": "M2",
        "version": "1.3.1",
        "horizon": 25,
    },
}


def _deadline(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError("deadline must be a nonnegative finite number of game seconds")
    return value


def candidates(segment, evidence):
    if segment not in CONFIGS:
        raise ValueError("unknown native observed segment")
    cfg = CONFIGS[segment]
    if evidence.get("game_id") != cfg["game_id"] or evidence.get("version_id") != cfg["version"]:
        raise ValueError("game/version provenance mismatch")
    if evidence.get("model_level") != cfg["model_level"]:
        raise ValueError("M2-only selector cannot claim a higher source model")
    if evidence.get("automatic_balance_ready", False) or evidence.get("normal_play_verified", False) or evidence.get("normal_browser_crosscheck", False):
        raise ValueError("unexpected validation claims")
    if segment == "shark-first-prestige":
        if evidence.get("independent_reference_crosscheck", False) or len(evidence["results"]) != 4:
            raise ValueError("expected precisely four controlled native Shark policies")
        rows = []
        for result in evidence["results"]:
            actual = result["actual"]
            goal = actual["first"]["prestigeReady"]
            if (goal is None) != (actual["final"]["prestigeReady"] is False):
                raise ValueError("Shark first Prestige reachability inconsistency")
            if actual["final"]["seconds"] > cfg["horizon"] or goal is not None and goal > cfg["horizon"]:
                raise ValueError("Shark event beyond observation horizon")
            rows.append({"policy_id": actual["policy"], "time_seconds": goal,
                         "extra": {"first_shark_level_15": actual["first"]["level15"],
                                   "first_s3": actual["first"]["firstS3"]}})
    else:
        if evidence.get("normal_browser_crosscheck") or evidence.get("horizon_seconds") != 25 or evidence.get("dt_seconds") != 0.5 or len(evidence["policies"]) != 5:
            raise ValueError("expected five fixed-clock TPT observations")
        if evidence.get("start_state_provenance") != "source modInfo.initialStartPoints, restricted source p startData and controlled empty early bonuses":
            raise ValueError("TPT start source changed")
        rows = []
        for result in evidence["policies"]:
            goal = result["second_prestige_seconds"]
            if goal is not None and (goal > cfg["horizon"] or goal < 0):
                raise ValueError("TPT event outside horizon")
            rows.append({"policy_id": result["policy"]["name"], "time_seconds": goal,
                         "extra": {"first_prestige_seconds": result["first_prestige_seconds"],
                                   "p11_purchase_seconds": result["p11_buy_seconds"]}})
    if len({r["policy_id"] for r in rows}) != len(rows):
        raise ValueError("duplicate policy")
    return rows


def select(segment, deadline_seconds, evidence):
    deadline = _deadline(deadline_seconds)
    entries = candidates(segment, evidence)
    rows = []
    for item in entries:
        t = item["time_seconds"]
        reason = "not_observed_by_horizon" if t is None else "observed_after_deadline" if t > deadline else None
        rows.append({**item, "meets_observed_deadline": reason is None, "exclusion_reason": reason})
    ranked = sorted((r for r in rows if r["meets_observed_deadline"]),
                    key=lambda x: (x["time_seconds"], x["policy_id"]))
    cfg = CONFIGS[segment]
    return {
        "segment": segment, "game_id": cfg["game_id"], "version_id": cfg["version"],
        "source_artifact": cfg["path"], "time_basis": "synthetic_game_seconds",
        "horizon_seconds": cfg["horizon"], "deadline_seconds": deadline,
        "model_level": "M2", "normal_play_verified": False,
        "automatic_balance_ready": False,
        "cross_game_ranking": False, "human_action_budget_verified": False,
        "ranking_rule": "fastest source-VM observed first valid event among meeting deadline; ties by policy ID",
        "best_observed_policy_id": ranked[0]["policy_id"] if ranked else None,
        "ranked_policy_ids": [r["policy_id"] for r in ranked],
        "policy_outcomes": rows,
        "limitations": [
            "Observed policy samples only; no untried or interpolated strategy optimization.",
            "Unobserved milestone is censored within its fixed horizon, not impossible.",
            "Only same-game same-start policies; no cross-game comparison or human timing.",
            "M2 original-source partial simulated inputs, no independent normal browser reference.",
            "Action-budget and clicks cannot be inferred from native scripted function calls.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--segment", required=True, choices=sorted(CONFIGS))
    parser.add_argument("--deadline", type=float, required=True, help="time since the experiment's own start (game seconds)")
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        config = CONFIGS[args.segment]
        source = json.loads((ROOT / config["path"]).read_text(encoding="utf-8"))
        output = select(args.segment, args.deadline, source)
    except (ValueError, KeyError) as exc:
        parser.error(str(exc))
    serialized = json.dumps(output, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(serialized, encoding="utf-8")
    else:
        print(serialized, end="")


if __name__ == "__main__":
    main()
