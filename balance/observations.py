"""Evidence-bounded comparison of declared observations vs the user-economy engine.

Never upgrades claims of native originality or verifies externally declared
provenance; a declared source sha is not a checked original source.
"""
from hashlib import sha256
from pathlib import Path
import json
import re

from .experiments import configured_run
from .goal_events import goal_times, validate_goal
from .model import amount

_REQUIRED_SCENARIO = {"initial_state_id", "policy_id", "time_unit"}
_SOURCE_KINDS = {"synthetic_fixture", "external_original_runtime"}
_HASH = re.compile(r"^[a-fA-F0-9]{64}$")


def compare_observations(config, reference, *, evidence_root=None):
    """Compare 1-24 observed or right-censored timing targets.

    Comparisons are invalid across unmatched declared starting state, policy or
    game-time units. Even matched metadata are assertions, not independent proof.
    """
    if not isinstance(reference, dict) or not isinstance(config, dict):
        raise ValueError("Reference and economy must be objects")
    scenario = reference.get("scenario")
    contract = config.get("comparison_contract")
    if (not isinstance(scenario, dict) or not isinstance(contract, dict)
            or not _REQUIRED_SCENARIO <= set(scenario)
            or not _REQUIRED_SCENARIO <= set(contract)):
        raise ValueError("Both sides must declare an explicit comparison scenario")
    if scenario != {key: contract[key] for key in scenario}:
        raise ValueError("Comparison contract disagrees: initial state, policy or units")
    if set(scenario) != _REQUIRED_SCENARIO or scenario["time_unit"] != "game_seconds":
        raise ValueError("Only complete game_seconds scenario contracts are accepted")
    if any(not isinstance(scenario[key], str) or not scenario[key].strip()
           for key in _REQUIRED_SCENARIO):
        raise ValueError("Scenario contract values must be nonempty strings")

    source = reference.get("source")
    if not isinstance(source, dict) or source.get("kind") not in _SOURCE_KINDS:
        raise ValueError("Source kind must identify a synthetic fixture or an external original")
    if not isinstance(source.get("identifier"), str) or not source["identifier"].strip():
        raise ValueError("Source identifier is required")
    if source["kind"] == "external_original_runtime":
        if not (isinstance(source.get("path"), str) and source["path"].strip()
                and isinstance(source.get("declared_sha256"), str)
                and _HASH.fullmatch(source["declared_sha256"])):
            raise ValueError("External claims require a source path and 64-digit declared hash")
    source_sha_verified = False
    if evidence_root is not None:
        if source["kind"] != "external_original_runtime":
            raise ValueError("Explicit source verification requires external_original_runtime")
        root = Path(evidence_root).resolve(strict=True)
        if not root.is_dir():
            raise ValueError("Evidence root must be a directory")
        relative = Path(source["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Evidence path must remain relative to the declared root")
        evidence = (root / relative).resolve(strict=True)
        if not evidence.is_relative_to(root) or not evidence.is_file():
            raise ValueError("Evidence file must stay inside declared root")
        if evidence.stat().st_size > 10_000_000:
            raise ValueError("Evidence file exceeds 10MB verification limit")
        actual_sha = sha256(evidence.read_bytes()).hexdigest()
        if actual_sha.lower() != source["declared_sha256"].lower():
            raise ValueError("Evidence SHA-256 does not match the declared source hash")
        source_sha_verified = True

    records = reference.get("observations")
    if not isinstance(records, list) or not 1 <= len(records) <= 24:
        raise ValueError("Provide 1 to 24 observations")
    horizon = amount(config["simulation"]["duration"])
    labels = set()
    parsed = []
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Observation must be an object")
        label, status = record.get("label"), record.get("status")
        if not isinstance(label, str) or label in labels:
            raise ValueError("Observation labels must be unique strings")
        labels.add(label)
        validated = validate_goal(config, label)
        if status == "observed":
            if set(record) != {"label", "status", "seconds", "tolerance_seconds"}:
                raise ValueError("Observed row must provide exact time and tolerance")
            observed = amount(record["seconds"])
            tolerance = amount(record["tolerance_seconds"])
            if observed > horizon:
                raise ValueError("Observation exceeds the matched comparison horizon")
            parsed.append((label, status, validated, observed, tolerance))
        elif status == "right_censored":
            if set(record) != {"label", "status", "observed_until_seconds"}:
                raise ValueError("Censored row must provide only the observation endpoint")
            endpoint = amount(record["observed_until_seconds"])
            if endpoint > horizon:
                raise ValueError("Censor endpoint exceeds model horizon")
            parsed.append((label, status, validated, endpoint, None))
        else:
            raise ValueError("Unknown observation status")

    result = configured_run(config, record_samples=False)
    predicted = goal_times(result, {label: validated for label, _, validated, _, _ in parsed})
    rows = []
    observed_count = matched_count = mismatched_count = missing_count = 0
    for label, status, _, evidence_time, tolerance in parsed:
        model_time = predicted[label]
        if status == "observed":
            observed_count += 1
            delta = model_time - evidence_time if model_time is not None else None
            abs_error = abs(delta) if delta is not None else None
            outcome = ("model_not_observed" if model_time is None
                       else "within_tolerance" if abs_error <= tolerance
                       else "time_mismatch")
            matched_count += outcome == "within_tolerance"
            mismatched_count += outcome == "time_mismatch"
            missing_count += outcome == "model_not_observed"
            rows.append({
                "label": label, "reference_status": status,
                "reference_seconds": evidence_time, "tolerance_seconds": tolerance,
                "model_seconds": model_time, "model_minus_reference_seconds": delta,
                "absolute_error_seconds": abs_error, "outcome": outcome,
            })
        else:
            # Right censoring does NOT establish the time of arrival after the
            # endpoint. A later or absent model event is not a measured match.
            outcome = ("censor_conflict" if model_time is not None
                       and model_time <= evidence_time else "censor_compatible_unverified")
            rows.append({
                "label": label, "reference_status": status,
                "observed_until_seconds": evidence_time,
                "model_seconds": model_time, "outcome": outcome,
            })

    fingerprint = sha256(json.dumps(config, sort_keys=True, ensure_ascii=False,
                                    default=str, separators=(",", ":")).encode("utf-8")).hexdigest()
    return {
        "scenario": scenario,
        "source": source,
        "model_config_sha256": fingerprint,
        "model_horizon_seconds": horizon,
        "observed_count": observed_count,
        "within_tolerance_count": matched_count,
        "time_mismatch_count": mismatched_count,
        "model_missing_count": missing_count,
        "censor_conflict_count": sum(row["outcome"] == "censor_conflict" for row in rows),
        "reference_coverage_complete": all(row["reference_status"] == "observed" for row in rows),
        "all_observed_rows_within_tolerance": observed_count > 0 and matched_count == observed_count,
        "rows": rows,
        "comparison_contract_only_declared_not_independently_verified": True,
        "external_source_sha_verified": source_sha_verified,
        "original_runtime_verified": False,
        "automatic_balance_ready": False,
    }
