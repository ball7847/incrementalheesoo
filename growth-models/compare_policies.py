"""Within-segment policy comparisons from pinned partial experimental evidence only.

No comparison here is an original browser-play trace, and no outcome is
automatically eligible for export to a new game's production balance model.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "growth-models" / "segment-registry.json"
OUTPUT = ROOT / "growth-models" / "policy-comparisons.json"

PAIR_SPECS = (
    ("dd-gold-to-fire-1800s", "miner-bulk-fire1-false-adult-false", "miner-single-fire1-false-adult-false", "single-versus-bulk-before-fire"),
    ("dd-gold-to-fire-1800s", "miner-bulk-fire1-true-adult-false", "miner-single-fire1-true-adult-false", "single-versus-bulk-with-fire1"),
    ("dd-save-to-adult-14400s", "miner-single-fire1-false", "miner-single-fire1-true", "fire-upgrade1-versus-none-single"),
    ("dd-save-to-adult-14400s", "miner-bulk-fire1-false", "miner-bulk-fire1-true", "fire-upgrade1-versus-none-bulk"),
    ("ce-cpu-first-150s", "production-1-cpuCost-1", "production-1.1-cpuCost-1", "production-plus10pct"),
    ("ce-cpu-first-150s", "production-1-cpuCost-1", "production-1-cpuCost-0.9", "cpu-cost-minus10pct"),
    ("tpt-prestige-two-15s", "delayed", "immediate", "immediate-vs-delayed"),
    ("shark-early-level-24s", "level-only", "level-and-s1", "s1-versus-level-only-before-level3"),
    ("imr-first-rank-60s", "idle", "first-rank-and-muscler", "rank-policy-versus-idle"),
    ("ad-second-dimension-300s", "cost-1-production-1", "cost-0.9-production-1", "cost-minus10pct"),
    ("ad-second-dimension-300s", "cost-1-production-1", "cost-1.1-production-1", "cost-plus10pct"),
    ("tpt-first-p11-two-prestige-25s", "first0_buy2", "first0_buy0", "tpt-native-immediate-p11-versus-delay2"),
    ("tpt-first-p11-two-prestige-25s", "first0_buy5", "first0_buy0", "tpt-native-immediate-p11-versus-delay5"),
    ("tpt-first-p11-two-prestige-25s", "first0_no_buy", "first0_buy0", "tpt-native-p11-buy-versus-never"),
    ("imr-muscler-level3-90s", "rank-delayed10-three", "rank-three-muscler", "imr-rank-immediate-versus-delay10"),
    ("imr-muscler-level3-90s", "rank-only", "rank-three-muscler", "imr-muscler3-versus-rank-only"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-false-fire4", "fire1-false-2-4", "dd-fire1off-fire4-versus-fire2-4-gold20m"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-false-2-4", "fire1-false-2-4-5", "dd-fire1off-fire5-short-target-tradeoff"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-true-fire4", "fire1-true-2-4", "dd-fire1on-fire4-versus-fire2-4-gold20m"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-true-2-4", "fire1-true-2-4-5", "dd-fire1on-fire5-short-target-gain"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-false-2-4-5", "fire1-false-5-4-2", "dd-fire1off-both-orderings"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-true-2-4-5", "fire1-true-5-4-2", "dd-fire1on-both-orderings"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-false-2-4", "fire1-false-5-4-2", "dd-fire1off-second-combo-order"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-false-none", "fire1-false-fire2", "dd-fire1off-no-investment-unreached"),
    ("dd-post-adult-fire2-4-5-14400s", "fire1-true-none", "fire1-true-2-4-5", "dd-fire1on-no-investment-unreached"),
    ("ce-cpu-base-reserve-240s", "base-first", "cpu-first", "ce-cpu-first-versus-base-saving-both-bought"),
    ("ce-cpu-base-reserve-240s", "cpu-only", "cpu-first", "ce-only-cpu-missing-base"),
    ("ce-cpu-base-reserve-240s", "base-only", "cpu-first", "ce-only-base-missing-cpu"),
    ("ce-cpu-base-reserve-240s", "no-buy", "cpu-first", "ce-no-buy-missing-both"),
    ("shark-investment-prestige-120s", "s1-once", "s1-repeat", "shark-120s-repeat-vs-once-level5"),
    ("shark-investment-prestige-120s", "s1-repeat", "s1-repeat-reset-first", "shark-120s-prestige-toggle-unreached"),
    ("shark-first-s2-reserve-320s", "s1-stop240-s2once", "s1-stop120-s2once", "shark-s2-stop120-vs-stop240"),
    ("shark-first-s2-reserve-320s", "s1-forever", "s1-stop120-s2once", "shark-s2-stop120-vs-always-s1"),
    ("shark-first-s2-reserve-320s", "s1-forever", "s1-stop240-s2once", "shark-s2-stop240-vs-always-s1"),
)


def build(registry):
    assert registry["model_assertions"] == {
        "normal_play_verified": 0, "independent_reference_crosschecked": 0,
        "automatic_balance_ready": 0}
    segments = {s["segment_id"]: s for s in registry["segments"]}
    rows = []
    for segment_id, baseline_id, candidate_id, comparison_id in PAIR_SPECS:
        segment = segments[segment_id]
        assert segment["start_state_provenance"] in ("injected", "game_initialization")
        assert segment["model_level"] == "M2" and not segment["independent_reference_crosscheck"]
        policies = {p["policy_id"]: p for p in segment["policies"]}
        base = policies[baseline_id]
        candidate = policies[candidate_id]
        assert base["goal_predicate"] == candidate["goal_predicate"]
        assert base["observation_horizon_seconds"] == candidate["observation_horizon_seconds"]
        base_t = base["time_to_event"]["metric_value"]
        candidate_t = candidate["time_to_event"]["metric_value"]
        both_reached = base_t is not None and candidate_t is not None
        delta = round(base_t - candidate_t, 9) if both_reached else None
        relative = round(delta / base_t, 9) if both_reached and base_t > 0 else None
        rows.append({
            "comparison_id": comparison_id,
            "segment_id": segment_id,
            "game_id": segment["game_id"],
            "goal_event": segment["goal_event"],
            "baseline_policy": baseline_id,
            "candidate_policy": candidate_id,
            "baseline_seconds": base_t,
            "candidate_seconds": candidate_t,
            "delta_seconds": delta,
            "improvement_fraction": relative,
            "time_basis": "game_seconds",
            "both_observed": both_reached,
            "missing_reason": None if both_reached else "one_or_both_policies_did_not_reach_goal_during_observation",
            "source_artifacts": segment["source_artifacts"],
            "start_state_provenance": segment["start_state_provenance"],
            "model_level": segment["model_level"],
            "independent_reference_crosscheck": False,
            "automatic_balance_ready": False,
        })
    return {
        "schema_version": "1.0.0",
        "method": "paired differences within the same legacy partial segment; no cross-game absolute-time ranking",
        "normal_play_verified": False,
        "automatic_balance_ready": False,
        "summary": {
            "within_segment_pairs": len(rows),
            "both_reached": sum(x["both_observed"] for x in rows),
            "unreached_pair_count": sum(not x["both_observed"] for x in rows),
        },
        "comparisons": rows,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = build(json.loads(SOURCE.read_text(encoding="utf-8")))
    if args.check:
        assert result == json.loads(OUTPUT.read_text(encoding="utf-8")), "Policy comparison snapshot diverged"
        print(json.dumps(result["summary"], ensure_ascii=False))
    else:
        payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output is not None:
            args.output.write_text(payload, encoding="utf-8")
        else:
            print(payload)


if __name__ == "__main__":
    main()
