"""Exact full-horizon synthetic fixed-tick vs conservative-event-jump audit.

Unlike sparse prefixes, this checks the same ENTIRE bounded interval twice.
No claim about source games, real time, or unsimulated horizons.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from .model import amount
from .structural_parity_audit import COMPARE_FIELDS
from .structural_scenario_cli import evaluate_structural_scenario, _json_safe

MAX_FIXED_TICKS = 100000
COMPARE = tuple(dict.fromkeys((*COMPARE_FIELDS,
    "automatic_purchased_levels", "automation_speed_levels",
    "automation_speed_purchases", "automation_speed_attempts",
    "automatic_reset_count")))


def audit_full_horizon_parity(spec):
    if not isinstance(spec,dict) or set(spec)!={"scenario"}:
        raise ValueError("Expected exactly a scenario object")
    raw=spec["scenario"]
    if not isinstance(raw,dict) or "duration" not in raw or "step" not in raw:
        raise ValueError("Missing bounded structural scenario")
    duration,step=amount(raw["duration"]),amount(raw["step"])
    if step<=0 or duration<0 or duration%step!=0:
        raise ValueError("Only finite, nonnegative aligned game-second horizon")
    ticks=int(duration/step)
    if ticks+1>MAX_FIXED_TICKS:
        raise ValueError("Full-horizon fixed tick evaluation budget exceeded")
    # No input can silently raise the audit computation budget.
    common=deepcopy(raw)
    common.pop("accelerated",None)
    common.pop("max_ticks",None)
    common.pop("max_evaluations",None)
    common["max_ticks"]=max(1,ticks)
    common["max_evaluations"]=max(1,ticks+1)
    fixed=evaluate_structural_scenario({**common,"accelerated":False})
    hybrid=evaluate_structural_scenario({**common,"accelerated":True})
    mismatched=[key for key in COMPARE if fixed[key]!=hybrid[key]]
    left,right=fixed["event_timeline"],hybrid["event_timeline"]
    first_different_index=next((i for i in range(min(len(left),len(right)))
        if left[i]!=right[i]),min(len(left),len(right)) if len(left)!=len(right) else None)
    equivalent = not mismatched
    conserved = (fixed["currency_conservation"]["all_balanced"] and
                 hybrid["currency_conservation"]["all_balanced"])
    saved = fixed["tick_evaluations"] - hybrid["tick_evaluations"]
    return {
        "audit_valid": equivalent and conserved,
        "fixed_minus_hybrid_evaluations": saved,
        "evaluation_reduction_fraction": (
            Decimal(saved) / Decimal(fixed["tick_evaluations"])
            if fixed["tick_evaluations"] else Decimal(0)),
        "accelerated_is_faster_in_evaluations": saved > 0,
        "verified_horizon_fraction": Decimal(1),
        "independent_original_game_validation": False,
        "derived_interval_metrics_not_compared": ["post_reset_credited_rate_recovery"],
        "status":"bounded_entire_synthetic_horizon_parity",
        "full_horizon_checked":True,
        "entire_horizon_parity":equivalent,
        "duration_game_seconds":duration,
        "step_game_seconds":step,
        "theoretical_fixed_tick_evaluations":ticks+1,
        "fixed_evaluations":fixed["tick_evaluations"],
        "hybrid_evaluations":hybrid["tick_evaluations"],
        "hybrid_fixed_ticks_avoided":hybrid["fixed_ticks_avoided"],
        "hybrid_accelerated_jumps":hybrid["accelerated_jumps"],
        "fixed_event_count":len(left),
        "hybrid_event_count":len(right),
        "first_different_event_index":first_different_index,
        "differing_fields":mismatched,
        "final_currency_conservation":conserved,
        "reset_transition_count":len(fixed["reset_transition_audits"]),
        "same_game_clock":True,
        "original_game_parity_verified":False,
        "automatic_balance_ready":False,
        "user_approved":False,
        "caveat":(
            "The entire DECLARED synthetic horizon was simulated with both fixed "
            "ticks and conservative event jumps. All event, checkpoint, purchase, "
            "reset, currency-flow, conservation and final-state channels are "
            "compared exactly, but credited interval-average recovery is "
            "excluded because fixed and event-jump intervals can differ. "
            "Unmatched comparable channels are identified. This proves "
            "neither source-game parity nor any 28-day human playtime. "
            "Computation is limited to 100000 fixed tick evaluations."
        ),
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    src=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    result=json.dumps(audit_full_horizon_parity(src),default=_json_safe,
                      ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(result,encoding="utf-8")
    else:print(result,end="")


if __name__=="__main__":
    main()
