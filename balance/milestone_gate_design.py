"""Select a new flag-only milestone gate from user-provided finite candidates.

Bounded synthetic fixed-tick experiment, never original-game balance approval.
"""
from copy import deepcopy
from decimal import Decimal

from .engine import Policy, run
from .model import amount, build_model, integer


def recommend_milestone_gate(spec):
    expected = {"economy", "currency", "milestone_id",
                "threshold_candidates", "target_seconds",
                "window_before", "window_after", "duration", "step"}
    if not isinstance(spec, dict) or set(spec) != expected:
        raise ValueError("Must explicitly supply all milestone search parameters")
    raw = spec["economy"]
    if not isinstance(raw, dict) or spec["currency"] not in raw.get("currencies", {}):
        raise ValueError("Unknown gate currency")
    ident = spec["milestone_id"]
    if not isinstance(ident, str) or not ident:
        raise ValueError("Missing milestone ID")
    if ident in raw.get("milestones", {}):
        raise ValueError("New milestone ID already exists")
    candidates = spec["threshold_candidates"]
    if not isinstance(candidates, list) or not 1 <= len(candidates) <= 100:
        raise ValueError("Supply 1..100 explicit candidate thresholds")
    amounts = [amount(v) for v in candidates]
    if len(amounts) != len(set(amounts)):
        raise ValueError("Candidate threshold duplicates")
    target = amount(spec["target_seconds"])
    before = amount(spec["window_before"])
    after = amount(spec["window_after"])
    horizon = amount(spec["duration"])
    step = amount(spec["step"])
    if step == 0 or horizon < target or target < before:
        raise ValueError("Invalid time target or horizon")
    if horizon > step * 100000:
        raise ValueError("Search exceeds 100000 fixed ticks per candidate")
    seen = []
    for value in amounts:
        variant = deepcopy(raw)
        variant.setdefault("milestones", {})[ident] = {
            "currency": spec["currency"], "threshold": str(value),
        }
        model = build_model(variant)
        trace = run(model, Policy(priority=(), mode="idle"), horizon, step,
                    record_samples=False)
        when = trace["milestones"].get(ident)
        qualified = when is not None and target - before <= when <= target + after
        seen.append({
            "threshold": str(value),
            "unlock_seconds": when,
            "qualified_target_window": qualified,
            "absolute_target_error_seconds": abs(when - target) if when is not None else None,
            "not_observed_within_horizon": when is None,
        })
    matched = [row for row in seen if row["qualified_target_window"]]
    matched.sort(key=lambda row: (row["absolute_target_error_seconds"],
                                  Decimal(row["threshold"])))
    best = matched[0] if matched else None
    return {
        "status": "qualified_hypothetical_candidate" if best else "no_qualified_candidate",
        "goal_seconds": target,
        "time_window_seconds": [target - before, target + after],
        "recommended_milestone": (
            {"id": ident, "currency": spec["currency"],
             "threshold": best["threshold"], "effect": "flag_only",
             "expected_unlock_seconds": best["unlock_seconds"]}
            if best else None
        ),
        "tested_candidates": seen,
        "original_source_verified": False,
        "new_content_user_approved": False,
        "automatic_balance_ready": False,
        "caveat": "Idle synthetic threshold search, not a source-game milestone or global optimum.",
    }
