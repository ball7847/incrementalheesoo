"""Bounded TPT P/p11/P source-observation-gated inverse economy design.

Use already-frozen original TPT 1.3.1 UI observations, not synthetic
reference checkpoints. Baseline must match all *observed* first/second
Prestige and p11 UI events under all three original policies, and preserve
the no-p11 right censor. A candidate is a NEW hypothetical economy:
the original game's observations do not verify the changed numbers.
"""
from copy import deepcopy
from decimal import Decimal, ROUND_CEILING
from itertools import product
from pathlib import Path
import importlib.util

from .experiments import configured_run
from .goal_events import validate_goal, goal_times
from .grid import apply_candidate
from .model import amount, integer, build_model
from .observations import compare_observations

_POLICY_ORDER = ("buy-now", "buy-at2", "no-p11")
_CONFIGS = {
    "buy-now": "tpt-p11-source-cache-buy-now.json",
    "buy-at2": "tpt-p11-source-cache-buy-at2.json",
    "no-p11": "tpt-p11-source-cache-no-p11.json",
}
_ROOT = Path(__file__).resolve().parents[1]
_ADAPTER = _ROOT / "growth-models/tpt_to_balance_observations.py"
_ALLOWED_AXES = frozenset({
    "/actions/p11/production/points", "/prestiges/p/threshold",
})


def _original_adapter():
    """Load only the checked-in, pinned original observation adapter."""
    spec = importlib.util.spec_from_file_location("_tpt_original_design_adapter", _ADAPTER)
    bridge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bridge)
    return bridge


def _read_pointer(config, pointer):
    obj = config
    for part in pointer[1:].split("/"):
        obj = obj[part.replace("~1", "/").replace("~0", "~")]
    return amount(obj)


def _original_policy_configs(root):
    from .model import load_config
    return {
        name: load_config(root / "balance/examples" / filename)
        for name, filename in _CONFIGS.items()
    }


def tpt_original_scoped_design(specification, *, evidence_root=_ROOT,
                               verify_half_step=False, max_candidates=36,
                               max_total_ticks=240000):
    """Find proposed numbers for hypothetical TPT-like economy over 3 policies.

    Targets may differ by policy. The pristine source-game baseline and
    censored behavior must be validated against pinned original observations
    *before* a candidate is simulated. Candidates are NOT source verified.
    """
    if not isinstance(specification, dict) or set(specification) != {
            "policy_goal_times", "variations", "absolute_tolerance_seconds"}:
        raise ValueError("Expected policy_goal_times, variations, absolute_tolerance_seconds")
    targets = specification["policy_goal_times"]
    if not isinstance(targets, dict) or set(targets) != {"buy-now", "buy-at2"}:
        raise ValueError("Each active original policy needs its own goal times")
    for policy, goals in targets.items():
        if not isinstance(goals, dict) or set(goals) != {"prestige:p#2"}:
            raise ValueError(f"Only the frozen second P event is supported: {policy}")
    tolerance = amount(specification["absolute_tolerance_seconds"])
    variations = specification["variations"]
    if not isinstance(variations, dict) or set(variations) != _ALLOWED_AXES:
        raise ValueError("Only the original P threshold and p11 production may vary")
    integer(max_candidates, 1)
    integer(max_total_ticks, 1)
    if max_candidates > 36 or max_total_ticks > 240000:
        raise ValueError("Exceeded bounded candidate or tick budget")

    base = _original_policy_configs(_ROOT)
    horizon = amount(base["buy-now"]["simulation"]["duration"])
    step = amount(base["buy-now"]["simulation"]["step"])
    origins = {path: _read_pointer(base["buy-now"], path) for path in _ALLOWED_AXES}
    for policy in _POLICY_ORDER:
        current = base[policy]
        if current["simulation"]["prestige_gate_mode"] != "source_preproduction_cache":
            raise ValueError("TPT original source-cache reset contract is required")
        if current["simulation"]["step"] != base["buy-now"]["simulation"]["step"]:
            raise ValueError("All original policies must use the same 50ms source tick")
        if any(_read_pointer(current, pointer) != origin
               for pointer, origin in origins.items()):
            raise ValueError("Original policy economic source baseline differs")

    wanted = {name: amount(targets[name]["prestige:p#2"]) for name in targets}
    if any(not 0 < time <= horizon for time in wanted.values()):
        raise ValueError("Targets must be positive within 25 original game seconds")

    axes = {}
    count = 1
    for path, axis in variations.items():
        if not isinstance(axis, list) or len(axis) != 3:
            raise ValueError("Each source parameter axis needs [low, high, samples]")
        low, high = amount(axis[0]), amount(axis[1])
        n = axis[2]
        integer(n, 2)
        if n > 25 or not low < high:
            raise ValueError("Axis requires increasing bounds and <=25 samples")
        axes[path] = [low + (high - low) * Decimal(i) / Decimal(n - 1)
                      for i in range(n)]
        count *= n
        if count > max_candidates:
            raise ValueError("Candidate grid exceeds the user-provided budget")

    # One baseline run per policy; every candidate replays all 3 policies,
    # plus the two half-step buyer policies if requested.
    per_run = int((horizon / step).to_integral_value(rounding=ROUND_CEILING)) + 1
    half_run = int((horizon / (step / 2)).to_integral_value(rounding=ROUND_CEILING)) + 1
    estimated = 3 * per_run + count * (3 * per_run + (2 * half_run if verify_half_step else 0))
    if estimated > max_total_ticks:
        raise ValueError("Estimated original gate and candidate tick budget exceeded")

    adapter = _original_adapter()
    reference = {policy: adapter.reference_for(policy, root=_ROOT) for policy in _POLICY_ORDER}
    original_gate = {}
    for policy in _POLICY_ORDER:
        result = compare_observations(base[policy], reference[policy], evidence_root=evidence_root)
        original_gate[policy] = result
        if (not result["external_source_sha_verified"]
                or not result["all_observed_rows_within_tolerance"]
                or result["time_mismatch_count"] or result["model_missing_count"]
                or result["censor_conflict_count"]):
            return {
                "status": "blocked_original_ui_baseline_mismatch",
                "original_policy_gate": original_gate,
                "candidate_count": 0, "qualified_candidate_count": 0,
                "selected_proposal": None, "candidate_rankings": [],
                "reason": "original UI event timings or censored observations disagree",
                "original_runtime_verified_for_modified_candidate": False,
                "automatic_balance_ready": False,
                "global_optimality_proven": False,
            }

    goal_def = validate_goal(base["buy-now"], "prestige:p#2")
    first_def = validate_goal(base["buy-now"], "prestige:p#1")
    purchase_def = validate_goal(base["buy-now"], "purchase:p11#1")
    paths = tuple(variations)
    candidates = []
    for sampled in product(*(axes[path] for path in paths)):
        values = dict(zip(paths, sampled))
        runs = {}
        issues = []
        for policy in _POLICY_ORDER:
            candidate = apply_candidate(base[policy], values)
            try:
                build_model(candidate)
                observed_run = configured_run(candidate, record_samples=False)
            except (ValueError, ArithmeticError, ZeroDivisionError) as exc:
                issues.append({"policy": policy, "type": "invalid_economy", "detail": str(exc)})
                runs[policy] = None
                continue
            times = goal_times(observed_run, {
                "first_p": first_def, "second_p": goal_def, "purchase_p11": purchase_def})
            runs[policy] = times
            native = reference[policy]["observations"]
            # Preserve original initial P at 0 and original purchase schedules,
            # and retain no-p11 unobserved policy as a negative control.
            if times["first_p"] != Decimal(0):
                issues.append({"policy": policy, "type": "first_reset_shifted"})
            if policy == "no-p11":
                if times["second_p"] is not None or times["purchase_p11"] is not None:
                    issues.append({"policy": policy, "type": "censored_negative_control_broken"})
            else:
                expected_purchase = Decimal(0) if policy == "buy-now" else Decimal(2)
                if times["purchase_p11"] != expected_purchase:
                    issues.append({"policy": policy, "type": "original_purchase_schedule_changed"})
        differences = {
            path: {
                "previous": origins[path], "proposed": values[path],
                "delta": values[path] - origins[path],
                "relative_delta": ((values[path] - origins[path]) / origins[path]
                                   if origins[path] else None),
            }
            for path in paths
        }
        change = sum((abs(values[path] - origins[path]) / origins[path]
                      if origins[path] else abs(values[path] - origins[path])
                      for path in paths), Decimal(0))
        errors = {}
        for policy in ("buy-now", "buy-at2"):
            observed = runs[policy]["second_p"] if runs[policy] is not None else None
            errors[policy] = abs(observed - wanted[policy]) if observed is not None else None
            if errors[policy] is None or errors[policy] > tolerance:
                issues.append({"policy": policy, "type": "outside_target_window"})
        half_step_results = None
        if verify_half_step:
            half_step_results = {}
            for policy in ("buy-now", "buy-at2"):
                case = apply_candidate(base[policy], values)
                case["simulation"]["step"] = step / 2
                try:
                    half_observed = goal_times(
                        configured_run(case, record_samples=False), {"second_p": goal_def})["second_p"]
                except (ValueError, ArithmeticError, ZeroDivisionError):
                    half_observed = None
                half_step_results[policy] = half_observed
                if half_observed is None or abs(half_observed - wanted[policy]) > tolerance:
                    issues.append({"policy": policy, "type": "half_step_outside_target_window"})
        candidates.append({
            "values": values, "changes": differences,
            "normalized_change_score": change,
            "policy_times": runs,
            "absolute_errors_seconds": errors,
            "half_step_second_p_seconds": half_step_results,
            "qualified": not issues,
            "violations": issues,
        })
    ranked = sorted(candidates, key=lambda entry: (
        not entry["qualified"], entry["normalized_change_score"],
        max((v for v in entry["absolute_errors_seconds"].values() if v is not None),
            default=Decimal("Infinity")),
        tuple(entry["values"][path] for path in paths),
    ))
    accepted = [row for row in ranked if row["qualified"]]
    return {
        "status": "qualified_hypothetical_design" if accepted else "no_qualified_hypothetical_design",
        "source_segment": "TPT 1.3.1 fresh P/p11/second P, original 50ms Vue UI observations",
        "original_policy_gate": original_gate,
        "original_event_coverage": "first P, p11 purchase, second P; no-p11 right censored through 25s",
        "requested_policy_goals_seconds": wanted,
        "absolute_tolerance_seconds": tolerance,
        "baseline_source_parameters": origins,
        "candidate_axes": axes,
        "candidate_count": len(ranked), "qualified_candidate_count": len(accepted),
        "selected_proposal": accepted[0] if accepted else None,
        "candidate_rankings": ranked,
        "estimated_max_total_ticks": estimated,
        "modified_candidate_is_new_economy_not_observed_original": True,
        "original_runtime_verified_for_modified_candidate": False,
        "original_source_overall_parity_proven": False,
        "global_optimality_proven": False,
        "automatic_balance_ready": False,
    }
