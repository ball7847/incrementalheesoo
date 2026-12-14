#!/usr/bin/env python3
"""Source-bounded verified E4/M3 segment index; never a license to auto-balance.

Only accepted pinned-source evidence from a FULL original-game reference run.
A legacy M1/M2 segment or a new candidate never silently enters this index.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARK_SOURCE = "growth-models/shark-first-s2-m3-evidence.json"
TPT_SOURCE = "growth-models/tpt-scoped-two-prestige-m3-evidence.json"
DEST = ROOT / "growth-models/verified-m3-segments.json"


def load(relative_path):
    p = ROOT / relative_path
    if not p.is_file():
        raise ValueError("missing source evidence: " + relative_path)
    return json.loads(p.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def make_index():
    shark = load(SHARK_SOURCE)
    tpt = load(TPT_SOURCE)
    for game, source in (("shark", shark), ("tpt", tpt)):
        require(source["game_id"] == game, "evidence refers to wrong game " + game)
        require(source["evidence_level"] == "E4" and source["model_level"] == "M3", "unsupported evidence stage " + game)
        require(source["automatic_balance_ready"] is False, "M3 must not imply auto-balance " + game)
        require(source["numeric_simulation_ready_for_user_game"] is False, "premature user game simulation " + game)
        require(source["source_artifacts"], "missing source artifacts " + game)
        for artifact in source["source_artifacts"]:
            require((ROOT / artifact).is_file(), "missing original artifact " + artifact)
    require(shark["status"] == "SCOPED_SOURCE_REFERENCE_VERIFIED", "Shark source reference not complete")
    require(shark["file_count_source_sha256_checked"] == 56, "Shark file coverage drift")
    require(shark["normal_source_path_verified"] is True, "Shark initial source path not verified")
    require(shark["scope_includes_prestige_reset"] is False, "Shark source scope changed")
    require(shark["goal_event_at_seconds"] == 188.2, "Shark goal time drift")
    require(shark["baseline_goal_event_at_seconds"] is None, "Shark unobserved baseline fabricated")
    require(shark["source_reference_checkpoints"] == 33, "Shark reference checkpoints changed")
    require(shark["source_vm_max_relative_error"] <= shark["tolerance"] <= 1e-8, "Shark source error outside verified bounds")
    require(shark["human_real_time_play_verified"] is False and shark["save_restore_verified"] is False, "Shark unverified system enabled")
    require(tpt["status"] == "SCOPED_ORIGINAL_GITHUB_SOURCE_UI_REFERENCE_VERIFIED", "TPT original GUI reference not complete")
    require(tpt["source_files_checked"] == 14 and tpt["source_files_matching_deployed"] == 13, "TPT source coverage drift")
    require(tpt["original_deployed_index_html_byte_equal"] is False, "TPT deployment mismatch was concealed")
    require(tpt["source_html_deployment_exception"]["path"] == "index.html", "unexpected TPT source mismatch")
    require(tpt["source_reference_checkpoints_matched"] == 47, "TPT checkpoints changed")
    require(tpt["source_checkpoint_max_relative_error"] <= 1e-8, "TPT browser reference drift")
    require(tpt["human_wall_clock_play_verified"] is False and tpt["save_restore_verified"] is False, "TPT unverified system enabled")
    tpt_policies = {p["policy"]: p for p in tpt["policies"]}
    require(set(tpt_policies) == {"buy-now", "buy-at2", "no-p11"}, "TPT policy cohort changed")
    require(tpt_policies["buy-now"]["second_prestige_ui_seconds"] == 10.05, "TPT immediate goal drift")
    require(tpt_policies["buy-at2"]["second_prestige_ui_seconds"] == 12.05, "TPT delay goal drift")
    require(tpt_policies["no-p11"]["second_prestige_ui_seconds"] is None, "TPT baseline target fabricated")
    require(tpt_policies["no-p11"]["second_prestige_missing_reason"] == "not_observed_within_25_game_seconds", "TPT censor missing")
    require(sum(p["source_reference_checkpoints_matched"] for p in tpt["policies"]) == 47, "TPT policy checkpoint sum differs")
    segments = [
        {
            "segment_id": shark["segment_id"], "game_id": "shark",
            "source_commit": shark["version_id"], "evidence_level": "E4", "model_level": "M3",
            "source_evidence": SHARK_SOURCE, "source_files_checked": 56,
            "verified_scope": "official fresh game initial state -> first s2 original DOM purchase",
            "time_basis": shark["time_basis"],
            "scheduler": shark["scheduler"],
            "goal": {"event": shark["goal_event"], "time_seconds": shark["goal_event_at_seconds"]},
            "baseline": {"policy": shark["baseline_policy"], "time_seconds": None,
                         "horizon_seconds": shark["horizon_seconds"], "reason": shark["baseline_goal_missing_reason"]},
            "checkpoint_count": shark["source_reference_checkpoints"],
            "max_reference_relative_error": shark["source_vm_max_relative_error"],
            "coverage": "official pinned live deployment source (56/56 SHA match)",
            "verified_policies": [shark["policy_scenario"], shark["baseline_policy"]],
            "unverified": ["full game", "all policies", "Prestige reset within this segment", "save/offline", "human time"],
            "automatic_balance_ready": False,
        },
        {
            "segment_id": tpt["segment_id"], "game_id": "tpt",
            "source_commit": tpt["source_commit"], "evidence_level": "E4", "model_level": "M3",
            "source_evidence": TPT_SOURCE, "source_files_checked": 14,
            "verified_scope": "official pinned GitHub original: first P UI -> p11 UI -> second P UI reset",
            "time_basis": tpt["time_basis"],
            "scheduler": "full original 50ms game loop with virtual Date.now",
            "goal": {"event": tpt["goal_event"], "time_seconds": 10.05, "policy": "buy-now"},
            "baseline": {"policy": "no-p11", "time_seconds": None,
                         "horizon_seconds": 25, "reason": tpt_policies["no-p11"]["second_prestige_missing_reason"]},
            "checkpoint_count": tpt["source_reference_checkpoints_matched"],
            "max_reference_relative_error": tpt["source_checkpoint_max_relative_error"],
            "coverage": "official pinned GitHub source; 13/14 deployed first-party SHA files match; deployed index.html differs",
            "verified_policies": ["buy-now", "buy-at2", "no-p11"],
            "unverified": ["public deployed index.html exact equivalence", "other layers", "save/offline", "human time"],
            "automatic_balance_ready": False,
        },
    ]
    return {
        "schema_version": 1,
        "scope": "strictly bounded independently original-browser referenced E4/M3 paths, not legacy partial models",
        "derived_only": True,
        "automatic_balance_ready": False,
        "cross_game_raw_currency_ranking_allowed": False,
        "certified_segments": len(segments),
        "games_with_scoped_m3": sorted({seg["game_id"] for seg in segments}),
        "legacy_segment_registry_unchanged": True,
        "segments": segments,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write derived catalog")
    parser.add_argument("--check", action="store_true", help="assert frozen catalog equals derived source evidence")
    parser.add_argument("--game", choices=("shark", "tpt"), help="filter printed catalog only")
    args = parser.parse_args()
    result = make_index()
    if args.check:
        require(DEST.is_file(), "catalog file missing")
        require(json.loads(DEST.read_text(encoding="utf-8")) == result, "verified catalog is stale or invalid")
    if args.write:
        DEST.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.game:
        result = {**result, "segments": [r for r in result["segments"] if r["game_id"] == args.game],
                  "selected_count": 1, "certified_segments_total": result["certified_segments"]}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
