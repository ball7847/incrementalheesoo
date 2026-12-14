"""Recompute bounded design-decision metrics from committed original-browser observations.

No new source runtime is executed. These comparisons do not establish global policy
optimality, E4/M3 certification or automatic balancing readiness.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "shark": "games/shark/second-prestige-7200s-summary.json",
    "ce": "games/ce/original-program-900s-summary.json",
    "dd": "growth-models/dd-native-seven-policy-3600s-frontier.json",
}

def load(name):
    return json.loads((ROOT / SOURCES[name]).read_text(encoding="utf-8"))

def calculate():
    shark, ce, dd = (load(k) for k in ("shark", "ce", "dd"))
    assert (shark["model_level"], ce["model_level"], dd["model_level"]) == ("M2", "M2", "M2")
    assert all(not x["automatic_balance_ready"] for x in (shark, ce, dd))
    sp = {p["policy"]: p for p in shark["policies"]}
    cp = {p["policy"]: p for p in ce["policies"]}
    dp = {p["policy_id"]: p for p in dd["policies"]}
    save = float(sp["save-shard"]["secondReadySinceFirstReset"])
    buy = float(sp["buy-p1"]["secondReadySinceFirstReset"])
    money_a = float(cp["alternate-inc-mine"]["final"]["money"])
    money_b = float(cp["rotate-inc-memory-mine"]["final"]["money"])
    rate_a = float(cp["alternate-inc-mine"]["final"]["moneyPerSecond"])
    rate_b = float(cp["rotate-inc-memory-mine"]["final"]["moneyPerSecond"])
    keep = dp["miner-reinvest"]["objectives"]
    stop = dp["cutoff1200"]["objectives"]
    gold_keep = float(keep["gold_balance_at_3600"])
    gold_stop = float(stop["gold_balance_at_3600"])
    rate_keep = float(keep["gold_per_second_at_3600"])
    rate_stop = float(stop["gold_per_second_at_3600"])
    return {
        "meta": {
            "new_original_runtime_executed": False,
            "scope": "three separate within-game, fixed-policy source comparisons",
            "model_level": "M2",
            "automatic_balance_ready": False,
            "source_paths": SOURCES,
        },
        "shark": {
            "source_version": shark["version_id"],
            "saved_shard_second_ready_seconds": save,
            "p1_second_ready_seconds": buy,
            "p1_time_saved_seconds": round(save - buy, 4),
            "p1_time_reduction_pct": round(100 * (save - buy) / save, 4),
            "save_to_p1_time_ratio": round(save / buy, 6),
        },
        "ce": {
            "source_version": ce["version_id"],
            "horizon_game_seconds": ce["horizon_game_seconds"],
            "money_ratio_memory_to_alternate": round(money_b / money_a, 6),
            "money_per_second_ratio": round(rate_b / rate_a, 6),
            "first_digit_two_alternate": cp["alternate-inc-mine"]["firstDigitTwo"],
            "first_digit_two_memory": cp["rotate-inc-memory-mine"]["firstDigitTwo"],
        },
        "dd": {
            "source_version": dd["source_commit"],
            "horizon_game_seconds": dd["horizon_game_seconds"],
            "cutoff1200_to_reinvest_gold_balance_ratio": round(gold_stop / gold_keep, 6),
            "cutoff1200_production_rate_reduction_pct": round(100 * (rate_keep - rate_stop) / rate_keep, 6),
            "first_dragon_seconds_both": [stop["first_dragon_seconds"], keep["first_dragon_seconds"]],
            "frontier_wealth_rate_count": sum(p["frontiers"]["wealth_vs_rate"]["status"] == "nondominated_observed" for p in dd["policies"]),
            "frontier_dragon_wealth_rate_count": sum(p["frontiers"]["dragon_wealth_rate"]["status"] == "nondominated_observed" for p in dd["policies"]),
        },
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail on unexpected source evidence changes")
    args = parser.parse_args()
    result = calculate()
    if args.check:
        assert result["shark"]["p1_time_saved_seconds"] == 4281.4
        assert result["shark"]["p1_time_reduction_pct"] == 67.032
        assert result["ce"]["money_per_second_ratio"] == 63.0
        assert result["ce"]["first_digit_two_alternate"] is None
        assert result["dd"]["frontier_wealth_rate_count"] == 4
        assert result["dd"]["frontier_dragon_wealth_rate_count"] == 5
        assert result["dd"]["first_dragon_seconds_both"] == [165, 165]
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
