"""TPT original UI evidence gate before hypothetical NEW upgrade design.

This module uses the already frozen original TPT 1.3.1 UI 3-policy
observations; it never claims the modified original has been run.
"""
from pathlib import Path
import importlib.util

from .model import load_config
from .observations import compare_observations
from .upgrade_recommend import recommend_unlock_upgrade

_ROOT = Path(__file__).resolve().parents[1]
_POLICIES = ("buy-now", "buy-at2", "no-p11")


def tpt_original_upgrade_recommend(specification, *, evidence_root=_ROOT,
                                   max_candidates=80, max_total_ticks=240000):
    adapter_spec = importlib.util.spec_from_file_location(
        "_tpt_original_upgrade_adapter",
        _ROOT / "growth-models/tpt_to_balance_observations.py")
    adapter = importlib.util.module_from_spec(adapter_spec)
    adapter_spec.loader.exec_module(adapter)
    original = {}
    for policy in _POLICIES:
        config = load_config(
            _ROOT / f"balance/examples/tpt-p11-source-cache-{policy}.json")
        report = compare_observations(
            config, adapter.reference_for(policy, root=_ROOT), evidence_root=evidence_root)
        original[policy] = {
            "within_tolerance_count": report["within_tolerance_count"],
            "all_observed_rows_within_tolerance": report["all_observed_rows_within_tolerance"],
            "time_mismatch_count": report["time_mismatch_count"],
            "model_missing_count": report["model_missing_count"],
            "censor_conflict_count": report["censor_conflict_count"],
            "external_source_sha_verified": report["external_source_sha_verified"],
            "reference_coverage_complete": report["reference_coverage_complete"],
        }
        if (not report["external_source_sha_verified"]
                or not report["all_observed_rows_within_tolerance"]
                or report["model_missing_count"] or report["time_mismatch_count"]
                or report["censor_conflict_count"]):
            return {
                "status": "blocked_original_tpt_ui_baseline",
                "original_policy_gate": original,
                "selected_upgrade": None, "candidate_count": 0,
                "original_runtime_verified_for_new_upgrade": False,
                "automatic_balance_ready": False,
            }

    case = load_config(
        _ROOT / "balance/examples/tpt-p11-source-cache-buy-now.json")
    result = recommend_unlock_upgrade(
        case, specification,
        max_candidates=max_candidates, max_total_ticks=max_total_ticks)
    result["original_policy_gate"] = original
    result["source_game_scope"] = (
        "TPT 1.3.1 pinned UI P/p11/P original baseline, "
        "new upgrade is a hypothetical change")
    result["original_game_reexecuted_with_new_content"] = False
    return result
