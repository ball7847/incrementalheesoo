#!/usr/bin/env python3
"""Derive policy investment evidence from pinned native-game observations.

No cross-game currency normalization, optimization, or auto-balancing permission.
"""
import argparse
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "shark": "growth-models/shark-first-s2-m3-evidence.json",
    "ce": "games/ce/quantum-upgrade31-policy-summary.json",
    "dd": "games/dd/platinum-yield-conversion-samples.json",
    "dd_gates": "games/dd/platinum-maxall-gate-samples.json",
}
OUTPUT = ROOT / "growth-models/investment-evidence-extension.json"


def dec(value):
    v = Decimal(str(value))
    assert v.is_finite()
    return v


def rounded(value):
    return str(value.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP))


def derive(data):
    sh, ce, dd, gates = (data[k] for k in ("shark", "ce", "dd", "dd_gates"))
    assert sh["game_id"] == "shark" and sh["model_level"] == "M3" and sh["evidence_level"] == "E4"
    assert sh["normal_source_path_verified"] is True
    assert sh["automatic_balance_ready"] is False
    assert ce["game_id"] == "ce" and ce["model_level"] == "M2" and ce["normal_play_verified"] is False
    assert dd["game_id"] == "dd" and dd["model_level"] == "M1"
    assert gates["game_id"] == "dd" and gates["automatic_balance_ready"] is False
    assert all(x["automatic_balance_ready"] is False for x in (ce, dd))
    shark = {
        "id": "first-tier-purchase-early-vs-no-upgrade",
        "game_id": "shark",
        "source_artifacts": [SOURCES["shark"]],
        "evidence_level": "E4",
        "model_level": "M3",
        "metric_scope": "fresh source start, exact 10Hz scripted actions, goal first s2 purchase",
        "metrics": {
            "first_s2_investment_seconds": str(sh["goal_event_at_seconds"]),
            "first_s2_no_s1_seconds": None,
            "no_s1_right_censor_seconds": sh["horizon_seconds"],
            "fish_balance_ratio_at_horizon": rounded(dec(sh["comparison_at_320s"]["invest_fish"]) / dec(sh["comparison_at_320s"]["baseline_fish"])),
            "fish_rate_ratio_at_horizon": rounded(dec(sh["comparison_at_320s"]["invest_fish_per_second"]) / dec(sh["comparison_at_320s"]["baseline_fish_per_second"])),
        },
        "design_use": "A first-tier purchase is a prerequisite for early downstream upgrade under this specific tested policy; censor unobserved baselines.",
        "limits": "Not all policy optima, human wall time, Prestige reset or automatically applicable to user game.",
    }
    rows = {(x["policy"], x["hz"]): x for x in ce["rows"]}
    assert len(rows) == 6
    stay, early, late = [rows[(n, 10)] for n in ("save", "buy31-at-2", "buy31-at-5")]
    assert stay["purchasedAt"] is None and late["purchasedAt"] == stay["first5"]
    assert early["purchasedAt"] < late["purchasedAt"]
    assert early["first5"] < stay["first5"]
    assert early["final"]["bought"] == ["31"] and stay["final"]["bought"] == []
    assert dec(early["final"]["available"]) == dec(early["final"]["qubit"]) - dec("2")
    assert dec(late["final"]["available"]) == dec(late["final"]["qubit"]) - dec("2")
    ce_pattern = {
        "id": "early-discrete-investment-vs-delayed-allocation",
        "game_id": "ce",
        "source_artifacts": [SOURCES["ce"]],
        "evidence_level": "E3",
        "model_level": "M2",
        "metric_scope": "conditional Lab1 original Quantum, native upgrade31 purchase, 60s, 10Hz",
        "metrics": {
            "upgrade31_cost_qubits": "2",
            "raw_qubit_rate_ratio": rounded(dec(early["final"]["speed"]) / dec(stay["final"]["speed"])),
            "saved_available_qubits_60s": stay["final"]["available"],
            "early_available_qubits_60s": early["final"]["available"],
            "late_available_qubits_60s": late["final"]["available"],
            "early_vs_saved_available_qubit_factor": rounded(dec(early["final"]["available"]) / dec(stay["final"]["available"])),
            "early_vs_late_available_qubit_factor": rounded(dec(early["final"]["available"]) / dec(late["final"]["available"])),
            "saved_first_5_qubit_ms": stay["first5"],
            "early_first_5_qubit_ms": early["first5"],
            "first_5_qubit_earlier_ms": stay["first5"] - early["first5"],
        },
        "design_use": "Track spendable currency separately from cumulative currency, and value the timing of reaching discrete thresholds.",
        "limits": "Injected prerequisites, not an initial normal game path; 60s local outcome, no global optimizer.",
    }
    dd_rows = {(r["input"]["gold"], r["input"]["level"]): r for r in dd["rows"]}
    assert len(dd_rows) == dd["cases"] == 20
    gold = "20000000"
    rewards = [dd_rows[(gold, rank)]["after"]["platinum"] for rank in range(4)]
    assert rewards == ["24", "72", "128", "202"]
    assert all(dd_rows[(gold, rank)]["after"]["gold"] == "0" and dd_rows[(gold, rank)]["after"]["cooldown"] == 3 for rank in range(4))
    dd_pattern = {
        "id": "log-currency-conversion-investment-crosses-buy-threshold",
        "game_id": "dd",
        "source_artifacts": [SOURCES["dd"]],
        "evidence_level": "E2",
        "model_level": "M1",
        "metric_scope": "injected Gold20m, conditional unlock3, no late modifiers, source Platinum yield+native conversion",
        "metrics": {
            "input_gold": gold,
            "platinum_by_fire_upgrade6_level_0_to_3": rewards,
            "platinum_3_vs_0_factor": rounded(dec(rewards[3]) / dec(rewards[0])),
            "first_platinum_upgrade_cost_from_separate_source_probe": "200",
            "first_fire6_rank_reaching_200_platinum": next(i for i, reward in enumerate(rewards) if dec(reward) >= dec("200")),
            "gold_after_conversion": "0",
            "conversion_cooldown": 3,
        },
        "design_use": "Log-based prestige rewards and bonus investment can interact to cross discrete upgrade affordability.",
        "limits": "Gold/Fire6 inputs injected; does not show that either upgrade or currency is normally attainable.",
    }
    divergent = next(x for x in gates["results"] if x["scenario"]["id"] == "direct-crosses-soft-ui-limit")
    assert divergent["scenario"]["magic10"] is False
    assert divergent["scenario"]["initialLevel7"] == 10
    assert divergent["direct"]["level"] == 11 and divergent["max"]["level"] == 10
    gate_pattern = {
        "id": "direct-buy-vs-max-all-eligibility-divergence",
        "game_id": "dd",
        "source_artifacts": [SOURCES["dd_gates"]],
        "evidence_level": "E2",
        "model_level": "M1",
        "metric_scope": "injected upgrade7 level10 no magic10, native direct purchase and max-all separate invocations",
        "metrics": {
            "starting_level": divergent["scenario"]["initialLevel7"],
            "direct_purchase_level": divergent["direct"]["level"],
            "max_all_purchase_level": divergent["max"]["level"],
            "direct_spends_platinum": dec(divergent["direct"]["platinum"]) < dec(divergent["max"]["platinum"]),
        },
        "design_use": "Do not assume direct buy and bulk-buy eligibility are equivalent; check actual UI availability separately.",
        "limits": "Original helper functions called in isolation; direct buy may not be possible through game UI at that point.",
    }
    return {
        "schema_version": 1,
        "derived_only": True,
        "automatic_balance_ready": False,
        "cross_game_currency_normalization_allowed": False,
        "scope": "4 evidence-bounded investment patterns over 3 games, no raw amount ranking across games",
        "pattern_count": 4,
        "patterns": [shark, ce_pattern, dd_pattern, gate_pattern],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = {k: json.loads((ROOT / rel).read_text(encoding="utf-8")) for k, rel in SOURCES.items()}
    output = derive(data)
    if args.check:
        assert output == json.loads(OUTPUT.read_text(encoding="utf-8")), "derived investment evidence drift"
    if args.write:
        OUTPUT.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("INVESTMENT_EVIDENCE_EXTENSION=" + json.dumps(output, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
