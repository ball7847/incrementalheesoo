"""Bounded 60-second trajectory ledger from pinned fresh DD original Chromium.

This is a deterministic transformation of verified M2 browser observations,
NOT another source run or a claim of optimal policies / human play time.
"""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "games/dd/fresh-miner-dragon-1200s-summary.json"
REFERENCE = ROOT / "games/dd/fresh-miner-dragon-600s-summary.json"
OUTPUT = ROOT / "growth-models/dd-native-1200s-pacing-ledger.json"
NAMES = ("miner-one", "miner-buy-max", "miner-reinvest")


def decimal_number(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError("invalid scalar")
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ValueError("negative or nonfinite source quantity")
    return number


def rounded(value):
    return round(value, 6)


def build(source, ref):
    if (source["game_id"] != "dd" or ref["game_id"] != "dd"
        or source["source_commit"] != ref["source_commit"]
        or source["time_basis"] != "synthetic_game_seconds"
        or source["horizon_seconds"] != 1200 or source["full_checkpoint_count"] != 3600
        or source["stored_every_60s_checkpoint_count"] != 60
        or source["model_level"] != "M2" or ref["model_level"] != "M2"
        or source["automatic_balance_ready"] is not False
        or ref["automatic_balance_ready"] is not False):
        raise ValueError("original source identity, evidence or policy scope changed")
    policies = {p["policy"]: p for p in source["policies"]}
    baseline = {p["policy"]: p for p in ref["policies"]}
    if set(policies) != set(NAMES) or not set(NAMES) <= set(baseline):
        raise ValueError("expected complete fresh official source cohort")
    ledger = []
    rows = {}
    for name in NAMES:
        policy, frozen = policies[name], baseline[name]
        samples = policy["checkpoints60s"]
        if len(samples) != 20 or policy["checkpoint_count"] != 1200:
            raise ValueError("missing 60s source observations")
        if [p["seconds"] for p in samples] != list(range(60, 1201, 60)):
            raise ValueError("invalid observed checkpoints")
        if policy["firstDragon"] != frozen["firstDragon"]:
            raise ValueError("original milestone drift")
        if policy["calls"]["click"] != 1200:
            raise ValueError("original action budget drift")
        if samples[-1] != policy["final"]:
            raise ValueError("1200s terminal source drift")
        for key in ("gold", "goldPerSecond", "fire", "miners"):
            value600, observed600 = decimal_number(samples[9][key]), decimal_number(frozen["final"][key])
            if not math.isclose(value600, observed600, rel_tol=1e-8, abs_tol=1e-8):
                raise ValueError("600s source reference drift " + name + " " + key)
        liquidity, production = [decimal_number(s["gold"]) for s in samples], [decimal_number(s["goldPerSecond"]) for s in samples]
        if any(s["gold"] == "NaN" for s in samples):
            raise ValueError("nonfinite source value")
        neg_intervals = [samples[i]["seconds"] for i in range(1,20) if liquidity[i] < liquidity[i-1]]
        ledger.append({
            "policy_id": name,
            "first_dragon_seconds": policy["firstDragon"],
            "original_click_calls": policy["calls"]["click"],
            "miner_single_success": policy["calls"]["minerSingle"],
            "miner_bulk_success": policy["calls"]["minerBulk"],
            "observed_gold_600": rounded(liquidity[9]),
            "observed_gold_1200": rounded(liquidity[-1]),
            "observed_gold_gain_600_to_1200": rounded(liquidity[-1] - liquidity[9]),
            "observed_gold_1200_over_600": rounded(liquidity[-1] / liquidity[9]) if liquidity[9] > 0 else None,
            "observed_production_600": rounded(production[9]),
            "observed_production_1200": rounded(production[-1]),
            "observed_miners_1200": int(samples[-1]["miners"]),
            "negative_gold_change_sample_end_seconds": neg_intervals,
            "negative_gold_change_sample_count": len(neg_intervals),
        })
        rows[name] = liquidity
    comparisons = []
    for step, seconds in enumerate(range(60,1201,60)):
        comparisons.append({
            "seconds": seconds,
            "gold_by_policy": {k: rounded(rows[k][step]) for k in NAMES},
            "reinvest_minus_bulk_gold": rounded(rows["miner-reinvest"][step] - rows["miner-buy-max"][step]),
            "reinvest_minus_one_gold": rounded(rows["miner-reinvest"][step] - rows["miner-one"][step]),
            "reinvest_more_gold_than_bulk": rows["miner-reinvest"][step] > rows["miner-buy-max"][step],
        })
    return {
        "schema_version": 1,
        "source_commit": source["source_commit"],
        "source_path": str(SOURCE.relative_to(ROOT)),
        "reference_600s": str(REFERENCE.relative_to(ROOT)),
        "source_ci_run": source["source_ci_run"],
        "time_basis": "synthetic_game_seconds",
        "resolution_seconds": 60,
        "policy_scope": list(NAMES),
        "model_level": "M2",
        "new_original_runtime_executed": False,
        "normal_human_play_verified": False,
        "automatic_balance_ready": False,
        "ledger": ledger,
        "observed_60s_comparisons": comparisons,
        "limitations": [
            "Derived from one pinned original Chromium run and its frozen 60s samples, not a new source execution.",
            "Negative 60s net Gold changes cannot identify or count individual purchases or instantaneous production dips.",
            "All three strategies include one scripted Gold click per synthetic game second and different Miner actions.",
            "No inference about unsampled seconds, public deployed SHA-mismatched files, human time or global optimality.",
            "Cross-game currency comparison, automatic balance and additional E4/M3 certification disallowed.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = build(json.loads(SOURCE.read_text(encoding="utf8")), json.loads(REFERENCE.read_text(encoding="utf8")))
    if args.check:
        if json.loads(OUTPUT.read_text(encoding="utf8")) != data:
            raise SystemExit("DD 1200s pacing ledger not reproducible")
    else:
        OUTPUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    print({"source": data["source_commit"], "policies": len(data["ledger"]), "checkpoints": len(data["observed_60s_comparisons"])})


if __name__ == "__main__":
    main()
