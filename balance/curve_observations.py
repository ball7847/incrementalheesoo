"""Compare bounded source-game economy curves without claiming original parity.

This is separate from event timing comparison; censoring remains in
compare-observations. All timestamps represent post-actions, pre-production
model samples at an exact game tick.
"""
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import json
import re

from .experiments import configured_run
from .model import amount

_FIELDS = ("balances", "rates")
_SCENARIO = ("initial_state_id", "policy_id", "time_unit")
_SHA = re.compile(r"^[0-9a-fA-F]{64}$")


def compare_curve(config, reference, *, evidence_root=None):
    contract = config.get("comparison_contract")
    scenario = reference.get("scenario")
    if (not isinstance(contract, dict) or not isinstance(scenario, dict)
            or set(contract) != set(_SCENARIO) or set(scenario) != set(_SCENARIO)
            or any(not isinstance(v, str) or not v.strip() for v in scenario.values())
            or contract != scenario or scenario["time_unit"] != "game_seconds"):
        raise ValueError("Exact initial-state, policy and game_seconds scenario match required")

    source = reference.get("source")
    if (not isinstance(source, dict) or source.get("kind") not in
            ("synthetic_fixture", "external_original_runtime")
            or not isinstance(source.get("identifier"), str) or not source["identifier"].strip()):
        raise ValueError("A declared synthetic or external original source is required")
    if source["kind"] == "external_original_runtime":
        if (not isinstance(source.get("path"), str) or not source["path"].strip()
                or not isinstance(source.get("declared_sha256"), str)
                or not _SHA.fullmatch(source["declared_sha256"])):
            raise ValueError("External source requires relative path and 64-digit declared hash")

    sha_verified = False
    if evidence_root is not None:
        if source["kind"] != "external_original_runtime":
            raise ValueError("Cannot verify source bytes of synthetic fixture")
        root = Path(evidence_root).resolve(strict=True)
        if not root.is_dir():
            raise ValueError("Evidence root must be a directory")
        relative = Path(source["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Evidence path must remain relative to root")
        file = (root / relative).resolve(strict=True)
        if not file.is_relative_to(root) or not file.is_file():
            raise ValueError("Evidence path escapes root or is not a file")
        if file.stat().st_size > 10_000_000:
            raise ValueError("Evidence file exceeds 10MB limit")
        if sha256(file.read_bytes()).hexdigest() != source["declared_sha256"].lower():
            raise ValueError("Evidence SHA-256 mismatch")
        sha_verified = True

    checkpoints = reference.get("checkpoints")
    if not isinstance(checkpoints, list) or not 1 <= len(checkpoints) <= 500:
        raise ValueError("Provide between 1 and 500 checkpoints")
    tolerances = reference.get("absolute_tolerances")
    if (not isinstance(tolerances, dict) or set(tolerances) != set(_FIELDS)
            or any(not isinstance(tolerances[field], dict) for field in _FIELDS)):
        raise ValueError("Specify absolute_tolerances.balances and .rates")
    currencies = set(config["currencies"])
    bound = {}
    for field in _FIELDS:
        bound[field] = {}
        for key, limit in tolerances[field].items():
            if key not in currencies:
                raise ValueError(f"Unknown model currency in tolerance: {key}")
            bound[field][key] = amount(limit)
    if not any(bound.values()):
        raise ValueError("At least one numeric currency metric is required")

    horizon = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    previous = None
    parsed = []
    for row in checkpoints:
        if not isinstance(row, dict) or set(row) != {"seconds", "phase", "balances", "rates"}:
            raise ValueError("Each checkpoint requires seconds, phase, balances and rates")
        if row["phase"] != "post_actions_pre_production":
            raise ValueError("Only model-aligned post_actions_pre_production checkpoints")
        second = amount(row["seconds"])
        if (second > horizon or (second % step != 0 and second != horizon)
                or (previous is not None and second <= previous)):
            raise ValueError("Checkpoint times must increase on the model's game-time grid")
        previous = second
        observed = {}
        for field in _FIELDS:
            values = row[field]
            if not isinstance(values, dict) or set(values) - set(bound[field]):
                raise ValueError(f"Unapproved currency fields or invalid {field} values")
            observed[field] = {key: amount(val) for key, val in values.items()}
        if not any(observed.values()):
            raise ValueError("Each checkpoint must measure at least one metric")
        parsed.append((second, observed))

    result = configured_run(config, record_samples=True)
    modeled = {sample["time"]: sample for sample in result["samples"]}
    failures = 0
    compared = 0
    max_errors = {field: {key: Decimal(0) for key in bound[field]} for field in _FIELDS}
    rows = []
    for second, observed in parsed:
        model = modeled[second]
        deltas = {}
        for field in _FIELDS:
            deltas[field] = {}
            for key, measured in observed[field].items():
                target = model[field][key]
                absolute = abs(target - measured)
                within = absolute <= bound[field][key]
                compared += 1
                failures += not within
                max_errors[field][key] = max(max_errors[field][key], absolute)
                deltas[field][key] = {
                    "original": measured, "model": target,
                    "model_minus_original": target-measured,
                    "absolute_error": absolute,
                    "tolerance": bound[field][key],
                    "within_tolerance": within,
                }
        rows.append({"seconds": second, "comparisons": deltas})
    return {
        "scenario": scenario,
        "source": source,
        "original_source_bytes_sha_verified": sha_verified,
        "checkpoints": len(parsed),
        "compared_numeric_fields": compared,
        "within_tolerance_fields": compared-failures,
        "mismatched_numeric_fields": failures,
        "all_compared_fields_within_tolerance": failures == 0,
        "max_absolute_errors_by_currency": max_errors,
        "rows": rows,
        "declared_scenario_independently_proven": False,
        "original_runtime_verified": False,
        "automatic_balance_ready": False,
    }
