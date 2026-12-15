"""Evidence-gated source-literal balance recommendations.

Compare declared baseline currency/rate checkpoints against the deterministic
model BEFORE proposing new numeric values. This is a guardrail for mismatched
models, not source-game runtime equivalence certification.
"""
from .curve_observations import compare_curve
from .source_literals import source_pinned_economy
from .source_proposal import source_backed_proposal


def calibrated_source_proposal(config, specification, manifest, observations,
                               *, source_root, evidence_root=None,
                               verify_half_step=False, max_candidates=36,
                               max_total_ticks=240000):
    """Return no recommendation unless baseline curves match all checkpoints.

    The source file hash is checked first. External observation files require
    a byte-verified evidence_root, while synthetic fixtures explicitly remain
    synthetic and do not acquire source-game provenance.
    """
    provenance = source_pinned_economy(config, manifest, source_root=source_root)
    if not isinstance(observations, dict):
        raise ValueError("Reference checkpoints must be an object")
    source = observations.get("source")
    if not isinstance(source, dict):
        raise ValueError("Reference must declare its source")
    if source.get("kind") == "external_original_runtime" and evidence_root is None:
        raise ValueError("External original runtime observations require an evidence root")
    comparison = compare_curve(config, observations, evidence_root=evidence_root)
    if source.get("kind") == "external_original_runtime" and not comparison[
            "original_source_bytes_sha_verified"]:
        raise ValueError("External observation file verification required")
    if not comparison["all_compared_fields_within_tolerance"]:
        return {
            "status": "blocked_baseline_curve_mismatch",
            "source_evidence": provenance,
            "baseline_curve_comparison": comparison,
            "proposal": None,
            "selected_economy_config": None,
            "blocking_reason": "baseline_observed_currency_or_rate_does_not_match_model",
            "original_runtime_verified": False,
            "automatic_balance_ready": False,
            "global_optimality_proven": False,
        }
    proposal = source_backed_proposal(
        config, specification, manifest, source_root=source_root,
        verify_half_step=verify_half_step,
        max_candidates=max_candidates,
        max_total_ticks=max_total_ticks)
    return {
        "status": ("qualified_proposal_after_baseline_curve_check"
                   if proposal["status"] == "qualified_proposal"
                   else "baseline_curve_matched_but_no_qualified_proposal"),
        "source_evidence": provenance,
        "baseline_curve_comparison": comparison,
        "proposal": proposal,
        "selected_economy_config": proposal["selected_economy_config"],
        "blocking_reason": None,
        "model_matches_declared_checkpoints_only": True,
        "other_policies_not_independently_reconciled": True,
        "source_observation_origin_independently_proven": False,
        "original_runtime_verified": False,
        "automatic_balance_ready": False,
        "global_optimality_proven": False,
    }
