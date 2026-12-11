"""Source-bounded two-goal policy frontier audit.

This is a secondary analysis of pinned M2 registry observations, NOT another
source execution, browser trace, or game-agnostic recommendation.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "growth-models" / "segment-registry.json"
OUTPUT = ROOT / "growth-models" / "multi-goal-frontiers.json"

# Explicitly compatible goals and starting-state strata; never infer them
# from similar-looking milestone names or combine injected prior states.
SPECS = (
    ("ce-cpu-base-reserve-240s", ("first_cpu", "first_base"), "all",
     lambda p: "same_game_initialization"),
    ("dd-post-adult-fire2-4-5-14400s", ("gold_20m", "gold_1e9"),
     "inheritedFire1", lambda p: "fire1-" + str(p["policy_params"]["inheritedFire1"]).lower()),
)


def build(registry):
    assert registry["model_assertions"]["normal_play_verified"] == 0
    assert registry["model_assertions"]["automatic_balance_ready"] == 0
    lookup = {s["segment_id"]: s for s in registry["segments"]}
    groups = []
    for segment_id, goals, stratification, key_fn in SPECS:
        s = lookup[segment_id]
        assert s["model_level"] == "M2"
        assert not s["independent_reference_crosscheck"]
        cohorts = {}
        for p in s["policies"]:
            assert p["observation_horizon_seconds"] > 0
            key = key_fn(p)
            values = {}
            for goal in goals:
                m = p["milestones"][goal]
                assert m["unit"] == "game_seconds" and not m["not_applicable"]
                value = m["metric_value"]
                assert value is None or 0 <= value <= p["observation_horizon_seconds"]
                values[goal] = value
            cohorts.setdefault(key, []).append({
                "policy_id": p["policy_id"], "times_seconds": values,
                "complete": all(v is not None for v in values.values())
            })
        for cohort, policies in sorted(cohorts.items()):
            complete = [p for p in policies if p["complete"]]
            for p in policies:
                p["dominated_by"] = []
                if p["complete"]:
                    for q in complete:
                        if p["policy_id"] == q["policy_id"]:
                            continue
                        pv, qv = p["times_seconds"], q["times_seconds"]
                        if all(qv[g] <= pv[g] for g in goals) and any(qv[g] < pv[g] for g in goals):
                            p["dominated_by"].append(q["policy_id"])
                p["frontier_status"] = (
                    "unassessable_missing_goal" if not p["complete"]
                    else "dominated" if p["dominated_by"] else "nondominated_observed"
                )
            groups.append({
                "segment_id": segment_id, "game_id": s["game_id"],
                "cohort": cohort, "stratification": stratification,
                "goals": list(goals), "source_artifacts": s["source_artifacts"],
                "start_state_provenance": s["start_state_provenance"],
                "observation_horizon_seconds": max(p["observation_horizon_seconds"] for p in s["policies"]),
                "model_level": "M2", "independent_reference_crosscheck": False,
                "policies": policies,
            })
    summary = {
        "cohorts": len(groups),
        "policies": sum(len(g["policies"]) for g in groups),
        "both_goals_observed": sum(p["complete"] for g in groups for p in g["policies"]),
        "missing_one_or_both_goals": sum(not p["complete"] for g in groups for p in g["policies"]),
        "nondominated_observed": sum(p["frontier_status"] == "nondominated_observed" for g in groups for p in g["policies"]),
        "dominated_observed": sum(p["frontier_status"] == "dominated" for g in groups for p in g["policies"]),
    }
    assert summary["policies"] == summary["both_goals_observed"] + summary["missing_one_or_both_goals"]
    return {
        "schema_version": "1.0.0",
        "analysis": "two-goal source-bounded observed Pareto frontier; ties retained",
        "normal_play_verified": False, "automatic_balance_ready": False,
        "limitations": [
            "Milestone times come from pre-existing M2 partial simulations; no new original runtime execution.",
            "Only policies with both goals observed can be compared for dominance.",
            "Missing goals are censored observations, not infinity or automatic domination.",
            "DD inherited Fire1 starts are different injected states and are never compared across cohorts.",
            "No claim of global optimality, human playtime, or production-balance eligibility.",
        ],
        "summary": summary, "cohorts": groups,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    expected = build(json.loads(SOURCE.read_text(encoding="utf-8")))
    serialized = json.dumps(expected, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        assert OUTPUT.read_text(encoding="utf-8") == serialized, "frontier snapshot is stale"
        print(expected["summary"])
    else:
        OUTPUT.write_text(serialized, encoding="utf-8")
        print(expected["summary"])


if __name__ == "__main__":
    main()
