#!/usr/bin/env python3
"""Compile evidence-bounded incremental-design patterns from frozen original-source observations.

This is NOT an optimizer, automatic balance certification, or cross-game raw value rank.
"""
import argparse
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "growth-models/design-pattern-evidence.json"
FILES = {
    "shark": "games/shark/prestige-recovery-samples.json",
    "ce": "games/ce/quantum-postreset-speed-samples.json",
    "dd": "games/dd/stage3-suffix-counterfactual-samples.json",
    "dd_pure": "games/dd/stage3-isolated-rate-samples.json",
    "imr": "games/imr/muscler-20hz-payback-samples.json",
    "tpt": "games/tpt/first-p11-clock-sensitivity-samples.json",
    "ad": "games/ad/boost-galaxy-native-gates-samples.json",
}


def numeric(value):
    if isinstance(value, bool) or value is None:
        raise ValueError("missing numeric datum")
    v = Decimal(str(value))
    if not v.is_finite():
        raise ValueError("non-finite source datum")
    return v


def rounded(v):
    return str(v.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP))


def build(data):
    for game in ("shark", "ce", "dd", "imr", "ad"):
        s = data[game]
        assert s["game_id"] == game
        assert s["model_level"] in ("M1", "M2")
        assert s["normal_play_verified"] is False
        assert s.get("automatic_balance_ready", False) is False  # absent means not certified
    assert data["dd_pure"]["game_id"] == "dd"
    assert data["dd_pure"]["normal_play_verified"] is False
    assert data["tpt"]["game_id"] == "tpt"
    assert data["tpt"]["source_model_level"] == "M2"
    assert data["tpt"]["normal_browser_crosscheck"] is False

    shark = data["shark"]
    saving = next(x for x in shark["results"] if x["policy"] == "save-first-shard")
    spending = next(x for x in shark["results"] if x["policy"] == "spend-first-shard-p1")
    wait = numeric(saving["nextPrestigeSeconds"])
    invest = numeric(spending["nextPrestigeSeconds"])
    assert wait > invest > 0
    assert saving["firstReset"]["afterP1"]["level"] == "0"
    assert spending["firstReset"]["afterP1"]["level"] == "1"
    shark_pattern = {
        "id": "prestige-reward-spend-vs-save",
        "game_id": "shark", "evidence_level": "E3", "model_level": "M2",
        "source_artifacts": [FILES["shark"]],
        "controlled_goal": "time to second Prestige from the first reset under the same fixed action policy",
        "metrics": {
            "shard_saved_next_prestige_seconds": str(wait),
            "shard_spent_p1_next_prestige_seconds": str(invest),
            "next_prestige_time_reduction_percent": rounded((wait - invest) / wait * 100),
            "effective_cycle_speed_factor": rounded(wait / invest),
            "p1_multiplier": spending["firstReset"]["afterP1"]["effect"],
        },
        "design_use": "A reward multiplier is not the reciprocal of the observed cycle-time ratio.",
        "limits": "10Hz synthetic purchase policy; no human play, independent browser, research or optimization proof.",
    }

    ce = data["ce"]
    labs = ce["controlled_native_effect_cases"]
    one = next(x for x in labs if x["labs"] == 1 and x["q36"] is False)
    three = next(x for x in labs if x["labs"] == 3 and x["q36"] is False)
    one_q36 = next(x for x in labs if x["labs"] == 1 and x["q36"] is True)
    three_q36 = next(x for x in labs if x["labs"] == 3 and x["q36"] is True)
    assert one["qubitsPerSecond"] == one_q36["qubitsPerSecond"]
    assert three["qubitsPerSecond"] == three_q36["qubitsPerSecond"]
    ce_pattern = {
        "id": "reset-reward-count-nonlinear-production",
        "game_id": "ce", "evidence_level": "E3", "model_level": "M2",
        "source_artifacts": [FILES["ce"]],
        "controlled_goal": "native Qubit/s immediately after Quantum Lab payout and isolated Lab count",
        "metrics": {
            "one_lab_qubits_per_second": one["qubitsPerSecond"],
            "three_lab_qubits_per_second": three["qubitsPerSecond"],
            "three_vs_one_lab_production_factor": rounded(numeric(three["qubitsPerSecond"]) / numeric(one["qubitsPerSecond"])),
            "q36_direct_same_lab_production_ratio": "1",
        },
        "design_use": "Extra reset rewards must be passed through the nonlinear production function.",
        "limits": "Injected RP/Money and Lab states; not a normal Quantum unlock or continuous Qubit collection route.",
    }

    dd = data["dd"]
    b = next(x for x in dd["scenarios"] if x["policy"] == "buy-stage3")
    h = next(x for x in dd["scenarios"] if x["policy"] == "defer-stage3")
    assert b["first"]["dragonStage3"] == 119709
    assert b["final"]["dragonStage"] == 3 and h["final"]["dragonStage"] == 2
    pure = data["dd_pure"]
    assert numeric(pure["fireRateRatio"]) == 100
    dd_pattern = {
        "id": "unlock-multiplier-vs-currency-liquidity",
        "game_id": "dd", "evidence_level": "E3", "model_level": "M2",
        "source_artifacts": [FILES["dd"], FILES["dd_pure"]],
        "controlled_goal": "same post-adult checkpoint and Fire investment policy; purchase versus defer Dragon Stage3",
        "metrics": {
            "stage3_purchase_at_seconds_from_prior_model": str(b["first"]["dragonStage3"]),
            "pure_stage3_fire_rate_multiplier": "100",
            "post_3600s_fire_rate_ratio_purchase_to_defer": rounded(numeric(b["final"]["firePerSecond"]) / numeric(h["final"]["firePerSecond"])),
            "post_3600s_gold_rate_ratio_purchase_to_defer": rounded(numeric(b["final"]["goldPerSecond"]) / numeric(h["final"]["goldPerSecond"])),
            "post_3600s_gold_liquidity_deficit": rounded(numeric(h["final"]["gold"]) - numeric(b["final"]["gold"])),
        },
        "design_use": "Track unlock production and post-purchase cash separately; chained reinvestment differs from pure effects.",
        "limits": "Both paths resume from an injected partial-model checkpoint; no Alchemy, UI, offline or complete initial route.",
    }

    imr = data["imr"]
    regimes = imr["regimes"]
    assert len(regimes) == 5
    assert [r["policy"] for r in regimes] == [
        "rank-only", "rank-one-muscler", "rank-two-muscler",
        "rank-three-muscler", "rank-five-muscler"]
    assert imr["experimental_clock_hz"] == 20
    imr_pattern = {
        "id": "investment-horizon-dependent-winner",
        "game_id": "imr", "evidence_level": "E3", "model_level": "M2",
        "source_artifacts": [FILES["imr"]],
        "controlled_goal": "maximum unspent Mass under same first Rank and each 0.05s time horizon",
        "metrics": {
            "evaluation_clock_hz": 20,
            "winner_regimes": regimes,
            "three_vs_five_completed_purchase_payback_seconds": next(
                x["first_net_balance_overtake_after_full_purchase_seconds"]
                for x in imr["pairwise"] if x["base"] == "rank-three-muscler" and x["candidate"] == "rank-five-muscler"
            ),
        },
        "design_use": "Investment priorities change with horizon; payback should start after the planned investment completes.",
        "limits": "Injected quote1 and synthetic purchase decisions; Mass balance is not global economic utility.",
    }

    tpt = data["tpt"]
    p = next(x for x in tpt["policies"] if x["policy"] == "first0_buy0")
    times = {str(row["dt_seconds"]): numeric(row["second_prestige_seconds"]) for row in p["clocks"]}
    assert times["0.1"] > times["0.5"] == times["0.05"]
    tpt_pattern = {
        "id": "decimal-accrual-precision-one-tick-drift",
        "game_id": "tpt", "evidence_level": "E3", "model_level": "M2",
        "source_artifacts": [FILES["tpt"]],
        "controlled_goal": "second Prestige at original p11 Point/s under 0.05/0.1/0.5s synthetic tick clocks",
        "metrics": {
            "second_prestige_at_0_05_seconds": str(times["0.05"]),
            "second_prestige_at_0_1_seconds": str(times["0.1"]),
            "second_prestige_at_0_5_seconds": str(times["0.5"]),
        },
        "design_use": "Numerical accumulation and strict >= thresholds can change time-to-event by a tick.",
        "limits": "Partial original p11 reset scheduler, not an independently measured browser time.",
    }

    ad = data["ad"]
    plain = next(x for x in ad["results"] if x["mode"] == "plain")
    boost = next(x for x in plain["dimensionRows"] if x["boosts"] == 0 and x["ownedDimensionAmount"] == x["requiredAmount"])
    galaxy = next(x for x in plain["galaxyRows"] if x["galaxies"] == 0 and x["ownedDimensionAmount"] == x["requiredAmount"])
    assert boost["requiredAmount"] == 20 and boost["tier"] == 4
    assert galaxy["requiredAmount"] == 80 and galaxy["tier"] == 8
    ad_pattern = {
        "id": "eligibility-separate-from-currency-cost",
        "game_id": "ad", "evidence_level": "E2", "model_level": "M1",
        "source_artifacts": [FILES["ad"]],
        "controlled_goal": "isolated native Dimension Boost and Galaxy required holdings",
        "metrics": {
            "first_boost_dimension_tier": boost["tier"],
            "first_boost_required_amount": boost["requiredAmount"],
            "first_galaxy_dimension_tier": galaxy["tier"],
            "first_galaxy_required_amount": galaxy["requiredAmount"],
        },
        "design_use": "Distinguish resource requirements, challenge permissions, and actual reset effects.",
        "limits": "Isolated getter and challenge stubs; does not measure full reset or time to requirement.",
    }

    patterns = [shark_pattern, ce_pattern, dd_pattern, imr_pattern, tpt_pattern, ad_pattern]
    assert len({x["id"] for x in patterns}) == len(patterns)
    assert len({x["game_id"] for x in patterns}) == 6
    return {
        "schema_version": 1,
        "derived_only": True,
        "independent_normal_play_reference": False,
        "automatic_balance_ready": False,
        "cross_game_raw_currency_ranking_allowed": False,
        "description": "Grounded design hypotheses from six separate limited original-source experiments, not certified game balance.",
        "pattern_count": len(patterns),
        "patterns": patterns,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = {k: json.loads((ROOT / filename).read_text(encoding="utf-8"))
            for k, filename in FILES.items()}
    result = build(data)
    if args.check:
        assert result == json.loads(OUT.read_text(encoding="utf-8")), "pattern index changed"
    if args.write:
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("DESIGN_PATTERN_INDEX=" + json.dumps(result, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
