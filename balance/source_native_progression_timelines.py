"""Reconstruct only source-pinned representative event intervals on identical clocks.

A verified checkpoint index provides frozen native-source observations. We
may calculate deltas only for the SAME game/source blob, clock, time origin
and explicit policy path. This is source-fixture pacing, not normal human
playtime, no independent whole-game parity and no synthetic balance tuning.
"""
import argparse
from collections import defaultdict
from decimal import Decimal
import json
from pathlib import Path

from .source_checkpoint_catalog import evaluate_source_checkpoint_catalog, CATALOG


def audit_native_progression_timelines(spec):
    if not isinstance(spec, dict) or spec:
        raise ValueError("Native progression timeline accepts an empty request only")
    # Revalidate frozen fixture SHA+field values on every call, fail closed.
    verified = evaluate_source_checkpoint_catalog({})
    index = json.loads(CATALOG.read_text(encoding="utf-8"))
    origins = {row["id"]: row for row in index["events"]}
    observations = verified["observations"]
    if set(origins) != {row["id"] for row in observations}:
        raise ValueError("Verified index IDs changed")
    groups = defaultdict(list)
    excluded = []
    for row in observations:
        definition = origins[row["id"]]
        if row["value_unit"] != "game_seconds" or not row["exact_event_timestamp_known"]:
            excluded.append({
                "id": row["id"], "game": row["game"], "reason": "count_not_timestamp",
                "observed_count": row["observed_value"],
                "source_file": row["source_file"],
                "source_blob_sha": row["source_blob_sha"],
            })
            continue
        path = definition["path"]
        # Different declared policy traces must never be merged. Source-level
        # shared root facts are not silently attributed to a policy branch.
        policy_index = (path[1] if len(path) >= 3
                        and path[0] == "policies" and type(path[1]) is int
                        else None)
        time = Decimal(row["observed_value"])
        if not time.is_finite() or time < 0:
            raise ValueError("Expected finite nonnegative source game seconds")
        key = (row["game"], row["source_file"], row["source_blob_sha"],
               row["time_axis"], row["time_origin"], policy_index)
        groups[key].append({
            "id": row["id"], "observed_source_game_seconds": time,
            "description": row["description"], "original_value_path": path,
        })
    timelines, total_intervals = [], 0
    for (game, source_file, sha, axis, origin, policy), events in sorted(
            groups.items(), key=lambda item: (
                item[0][0], item[0][5] is None,
                item[0][5] if item[0][5] is not None else -1,
                item[0][4], item[0][3])):
        events.sort(key=lambda x: (x["observed_source_game_seconds"], x["id"]))
        # Same-timestamp events have no verified order. Group them into a
        # simultaneous observation cluster rather than inferring which fired
        # first from alphabetical IDs.
        clusters = []
        for event in events:
            time=event["observed_source_game_seconds"]
            if clusters and clusters[-1]["source_game_seconds"]==time:
                clusters[-1]["event_ids"].append(event["id"])
            else:
                clusters.append({"source_game_seconds": time, "event_ids": [event["id"]]})
        intervals = []
        for first, second in zip(clusters, clusters[1:]):
            delta=second["source_game_seconds"]-first["source_game_seconds"]
            if delta <= 0:
                raise ValueError("Nonincreasing distinct source clock")
            intervals.append({
                "from_ids": first["event_ids"],
                "to_ids": second["event_ids"],
                "from_time": first["source_game_seconds"],
                "to_time": second["source_game_seconds"],
                "elapsed_source_game_seconds": delta,
                "same_declared_policy": True,
                "same_source_clock": True,
                "source_runtime_scope": "source_pinned_scripted_fixture",
                "coincident_event_order_inferred": False,
            })
        total_intervals += len(intervals)
        timelines.append({
            "game": game,
            "policy_index": policy,
            "source_file": source_file,
            "source_blob_sha": sha,
            "source_clock_axis": axis,
            "time_origin": origin,
            "event_count": len(events),
            "events": events,
            "observation_clusters": clusters,
            "same_timestamp_event_order_inferred": False,
            "adjacent_intervals": intervals,
            "normal_human_playtime_verified": False,
            "full_game_parity_verified": False,
        })
    return {
        "status": "source_pinned_same_policy_event_timelines",
        "source_game_count": verified["source_game_count"],
        "source_observation_count": verified["observation_count"],
        "timeline_count": len(timelines),
        "same_clock_adjacent_interval_count": total_intervals,
        "timelines": timelines,
        "non_timestamp_observations": excluded,
        "source_files_sha_revalidated": True,
        "clock_conversion_performed": False,
        "cross_policy_intervals_calculated": False,
        "cross_game_intervals_calculated": False,
        "original_full_game_parity_verified": False,
        "human_28day_shark_runtime_inferred": False,
        "automatic_balance_ready": False,
        "user_game_changes_applied": False,
        "caveat": (
            "Only source-fixture observations pinned to the current catalog "
            "and identical policy, clock and time origin are subtracted. "
            "Root-level shared event facts are NOT joined to policy paths, "
            "and count-only AD observations cannot yield timestamps. The "
            "scripted source game clock is not human wall time or proof "
            "of normal full-game play or optimal strategy."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    from .structural_scenario_cli import _json_safe
    value=json.dumps(audit_native_progression_timelines({}),
                     default=_json_safe,ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(value,encoding="utf-8")
    else:
        print(value,end="")


if __name__=="__main__":
    main()
