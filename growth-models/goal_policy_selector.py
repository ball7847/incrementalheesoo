"""Evidence-bounded goal-time policy selector, NOT a gameplay optimizer.

Only recommends among *observed* original-source partial M2 policy samples.
An unobserved or horizon-censored target is unknown, never automatically a loss.
Cross-state, cross-game and unverified normal-play comparisons are rejected.
"""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "growth-models" / "segment-registry.json"
FRONTIERS = ROOT / "growth-models" / "multi-goal-frontiers.json"

SUPPORTED = {
    "ce-cpu-base-reserve-240s": ("first_cpu", "first_base"),
    "dd-post-adult-fire2-4-5-14400s": ("gold_20m", "gold_1e9"),
    "shark-investment-prestige-120s": ("shark_level_4", "shark_level_5", "prestige_available"),
    "shark-first-s2-reserve-320s": ("shark_level_6", "shark_level_7", "first_s2", "prestige_available"),
}

def _num(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{label} must be a finite nonnegative number")
    return value

def _cohorts(segment, frontier):
    matches = [c for c in frontier["cohorts"] if c["segment_id"] == segment["segment_id"]]
    if matches:
        result = {}
        ids = {p["policy_id"] for p in segment["policies"]}
        for c in matches:
            pids = [p["policy_id"] for p in c["policies"]]
            if not set(pids) <= ids or c["game_id"] != segment["game_id"]:
                raise ValueError("frontier cohort does not match source registry")
            result[c["cohort"]] = set(pids)
        if set.union(*result.values()) != ids or sum(map(len, result.values())) != len(ids):
            raise ValueError("frontier policy cohorts incomplete or overlapping")
        return result
    if segment["segment_id"] in ("shark-investment-prestige-120s", "shark-first-s2-reserve-320s"):
        if segment["start_state_provenance"] != "game_initialization":
            raise ValueError("unexpected Shark start state")
        return {"same_game_initialization": {p["policy_id"] for p in segment["policies"]}}
    raise ValueError("segment has no verified comparison cohort")

def _value(policy, goal, segment):
    if (goal == "shark_level_5" and segment["segment_id"] == "shark-investment-prestige-120s") or \
       (goal == "first_s2" and segment["segment_id"] == "shark-first-s2-reserve-320s"):
        sample = policy["time_to_event"]
    else:
        sample = policy["milestones"][goal]
    if sample["unit"] != "game_seconds":
        raise ValueError("unsupported time unit")
    if sample["not_applicable"]:
        raise ValueError("goal not applicable")
    v = sample["metric_value"]
    if v is not None and _num(v, "observed goal time") > policy["observation_horizon_seconds"]:
        raise ValueError("goal time exceeds horizon")
    return v

def _actions(policy):
    a = policy.get("actions")
    if a is None:
        return None
    if not isinstance(a, dict) or not a or any(
        not isinstance(v, int) or isinstance(v, bool) or v < 0 for v in a.values()
    ):
        raise ValueError("unsupported policy action counter")
    # Original snapshots are scripted decisions; not all are human click counts.
    return sum(a.values())

def select(registry, frontier, segment_id, deadlines, *, cohort=None, action_cap=None):
    if segment_id not in SUPPORTED:
        raise ValueError("unsupported segment: only explicitly compatible observed cohorts are allowed")
    if not deadlines or not isinstance(deadlines, dict):
        raise ValueError("supply at least one target deadline")
    if any(g not in SUPPORTED[segment_id] for g in deadlines):
        raise ValueError("goal is not an approved milestone for this segment")
    if action_cap is not None and (not isinstance(action_cap, int) or isinstance(action_cap, bool) or action_cap < 0):
        raise ValueError("action cap must be a nonnegative integer")
    deadlines = {g: _num(v, f"{g} deadline") for g, v in deadlines.items()}
    segments = [s for s in registry["segments"] if s["segment_id"] == segment_id]
    if len(segments) != 1:
        raise ValueError("segment missing or duplicated")
    seg = segments[0]
    if seg["model_level"] != "M2" or seg["independent_reference_crosscheck"]:
        raise ValueError("selector only covers known partial M2 observations")
    groups = _cohorts(seg, frontier)
    if cohort is None:
        if len(groups) != 1:
            raise ValueError("a comparable starting-state cohort must be explicitly selected")
        cohort = next(iter(groups))
    if cohort not in groups:
        raise ValueError("unknown cohort")
    selected = [p for p in seg["policies"] if p["policy_id"] in groups[cohort]]
    results = []
    for p in selected:
        times = {g: _value(p, g, seg) for g in deadlines}
        budget = _actions(p)
        reasons = []
        if action_cap is not None:
            if budget is None:
                reasons.append("action_count_unavailable")
            elif budget > action_cap:
                reasons.append("action_cap_exceeded")
        for g, deadline in deadlines.items():
            if times[g] is None:
                reasons.append(f"{g}:not_observed_within_horizon")
            elif times[g] > deadline:
                reasons.append(f"{g}:observed_after_deadline")
        feasible = not reasons
        results.append({
            "policy_id": p["policy_id"],
            "observed_times_seconds": times,
            "scripted_action_count": budget,
            "meets_observed_constraints": feasible,
            "reasons": reasons,
        })
    # Lexicographic ranking is an explicit user-selected *goal order*, not a universal
    # game preference. Ties retain sorted policy IDs; no invented interpolated values.
    eligible = sorted((p for p in results if p["meets_observed_constraints"]),
                      key=lambda p: tuple(p["observed_times_seconds"][g] for g in deadlines) + (p["policy_id"],))
    return {
        "segment_id": segment_id,
        "game_id": seg["game_id"],
        "version_id": seg["version_id"],
        "cohort": cohort,
        "start_state_provenance": seg["start_state_provenance"],
        "model_level": seg["model_level"],
        "normal_play_verified": False,
        "automatic_balance_ready": False,
        "source_artifacts": seg["source_artifacts"],
        "goals_deadlines_seconds": deadlines,
        "ranking_method": "lexicographic_first_observed_goal_then_next; only feasible observed policies",
        "scripted_action_cap": action_cap,
        "action_metric_limit": "scripted policy calls, not comparable human workload or automated actions",
        "ranked_feasible_policy_ids": [p["policy_id"] for p in eligible],
        "best_observed_policy_id": eligible[0]["policy_id"] if eligible else None,
        "policy_outcomes": results,
        "limitations": [
            "Only fixed policy samples; does not create or simulate a new balance.",
            "Unobserved goals are censored: cannot establish actual feasibility or failure.",
            "Models are M2 and no normal/browser-play or independent reference crosscheck exists.",
            "DD cohorts have different injected Fire1 start states and cannot be compared.",
            "Lexicographic priority is a user constraint, not a globally optimal game strategy.",
        ],
    }

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--segment", required=True, choices=sorted(SUPPORTED))
    ap.add_argument("--goal", action="append", required=True, metavar="MILESTONE=SECONDS",
                    help="Repeat for multiple goals, evaluated in specified priority order")
    ap.add_argument("--cohort")
    ap.add_argument("--action-cap", type=int)
    ap.add_argument("--output")
    args = ap.parse_args()
    goals = {}
    for arg in args.goal:
        if "=" not in arg:
            ap.error("goal must be MILESTONE=SECONDS")
        k, raw = arg.split("=", 1)
        if k in goals:
            ap.error("duplicate goal")
        try:
            goals[k] = float(raw)
        except ValueError:
            ap.error("deadline must be numeric")
    try:
        result = select(json.loads(REGISTRY.read_text(encoding="utf-8")),
                        json.loads(FRONTIERS.read_text(encoding="utf-8")),
                        args.segment, goals, cohort=args.cohort, action_cap=args.action_cap)
    except ValueError as exc:
        ap.error(str(exc))
    serialized = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(serialized, encoding="utf-8")
    else:
        print(serialized, end="")

if __name__ == "__main__":
    main()
